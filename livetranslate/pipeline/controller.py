"""Audio, ASR and serial translation orchestration."""

from livetranslate.config.defaults import DEFAULT_SOURCE_LANGUAGE, ASR_IGNORED_TEXTS, USER_DEFAULTS

import logging
import os
import queue
import threading
import time
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

import numpy as np

from livetranslate.asr.crispasr import ASRSettings, CrispASREngine, SAMPLE_RATE
from livetranslate.asr.language_detection import detect_source_language, language_content
from livetranslate.audio.capture import AudioCapture
from livetranslate.config.languages import same_translation_language
from livetranslate.translation.history import normalize_source
from livetranslate.translation.protocol import PLAMO_EMPTY_AFTER_RETRY
from livetranslate.translation.translator import Translator, APITranslationError
from livetranslate.translation.configuration import prepare_translator, close_translator
from livetranslate.i18n import t, target_language_selection
from livetranslate.asr.local_settings import CRISPASR_SETTINGS
from livetranslate.startup import gui_step, mark


log = logging.getLogger("LiveTranslate")


@dataclass(frozen=True)
class _ASRTrigger:
    generation: int
    reason: str


@dataclass(frozen=True)
class _DeferredSource:
    generation: int
    translator: Translator
    msg_id: int
    text: str


class LiveTranslateApp:
    def __init__(self, config, *, warning=None):
        self._config = config
        self._running = False
        self._runtime_settings = {}

        mark("Audio device initialization started")
        self._audio = AudioCapture(
            device=config["audio"].get("device"),
            sample_rate=config["audio"]["sample_rate"],
            chunk_duration=config["audio"]["chunk_duration"],
        )
        self._audio.on_device_error = self._on_device_error
        mark("Audio device initialized")
        self._asr = None
        self._preloaded = None
        self.translation_readiness = None
        self._asr_config_key = None
        self._asr_lock = threading.RLock()
        self._asr_generation = 0
        self._accept_asr_results = False
        self._crispasr_audio_revision = None
        self._target_language = target_language_selection(config["translation"]["target_language"])
        self._hide_same_language_subtitles = USER_DEFAULTS["hide_same_language_subtitles"]
        # The initial SettingsService publication selects the committed model
        # before start(); do not construct an unused default API client.
        self._translator = None
        self._active_translator = None
        self._overlay = None
        self._subwin = None
        self._warning = warning
        self._settings_service = None
        self._capture_thread = None
        self._asr_thread = None
        self._asr_queue = queue.Queue()
        self._translation_queue = queue.Queue()
        self._translation_lock = threading.Lock()
        self._translation_thread = None


        # Memory diagnostic state
        import psutil
        self._mem_proc = psutil.Process(os.getpid())
        self._mem_baseline_mb = self._mem_proc.memory_info().rss / 1024 / 1024
        self._mem_threshold_mb = 4096
        self._mem_warned = False
        self._mem_warning_callback = None

        self._asr_count = 0
        self._translate_count = 0
        self._total_prompt_tokens = 0
        self._total_completion_tokens = 0
        self._total_cost = Decimal(0)
        self._msg_id = 0

    def _on_device_error(self, device, name, detail):
        if self._running and self._overlay:
            self._overlay.update_monitor(0.0, None)
            self._overlay.audio_device_error(device, name, detail)

    def retry_failed_devices(self):
        if self._running:
            self._audio.retry_failed_devices()

    def set_overlay(self, overlay):
        self._overlay = overlay

    def set_subtitle_window(self, subwin):
        self._subwin = subwin

    def adopt_preloaded(self, engine):
        # No PCM is fed before start(). The initial settings publication
        # attaches the already-loading session to the selected audio source.
        self._preloaded = engine

    def bind_settings(self, service):
        self._settings_service = service
        service.settings_changed.connect(self._on_settings_changed)
        service.bind_translator(Translator, self._install_translator)

    def _on_settings_changed(self, settings):
        gui_step("Runtime settings received")
        previous = self._runtime_settings
        def changed(key):
            return key in settings and (key not in previous or previous[key] != settings[key])

        audio_changed = changed("audio_device") or changed("mic_device")
        if audio_changed:
            self._audio.set_devices(settings.get("audio_device", previous.get("audio_device")),
                                    settings.get("mic_device", previous.get("mic_device")))
        gui_step("Runtime audio settings applied")
        if not previous or audio_changed or any(changed(key) for key in (
                "asr_language", CRISPASR_SETTINGS)):
            self._configure_crispasr(settings)
        gui_step("Runtime ASR configured")
        if changed("target_language") or changed("hide_same_language_subtitles"):
            with self._translation_lock:
                if changed("target_language"):
                    self._target_language = settings["target_language"]
                    if self._translator:
                        self._translator.set_target_language(self._target_language)
                if changed("hide_same_language_subtitles"):
                    self._hide_same_language_subtitles = settings["hide_same_language_subtitles"]
        if changed("timeout") and self._translator:
            self._translator.set_timeout(settings["timeout"])
        gui_step("Runtime translator settings applied")
        self._runtime_settings = settings

    def _configure_crispasr(self, settings):
        asr_config = self._config["asr"]
        try:
            if self._config["audio"]["sample_rate"] != SAMPLE_RATE:
                raise ValueError("CrispASR requires audio.sample_rate to be 16000")
            local_settings = settings.get(CRISPASR_SETTINGS) or {}
            source_language = settings.get("asr_language", asr_config.get("language", DEFAULT_SOURCE_LANGUAGE))
            config_key = (local_settings, source_language)
            if self._asr is not None and self._asr_config_key == config_key:
                native_settings = self._asr.settings
            else:
                native_settings = ASRSettings.from_settings(
                    local_settings, source_language,
                )
            with self._asr_lock:
                previous = self._asr
                preloaded = getattr(self, "_preloaded", None)
                if preloaded is not None:
                    self._preloaded = None
                    if preloaded.settings.model_key == native_settings.model_key:
                        self._asr = preloaded
                        self._asr_generation = preloaded.generation
                        self._crispasr_audio_revision = self._audio.source_revision
                        preloaded.on_result = self._on_crispasr_result
                        preloaded.on_trigger = self._on_crispasr_trigger
                        preloaded.on_connection = self._on_crispasr_connection
                        preloaded.update_runtime_settings(native_settings)
                        self._asr_config_key = config_key
                        if self._overlay:
                            label = ("crispasr_disconnected" if preloaded.model_failed else
                                     "crispasr_connected" if preloaded.model_ready.is_set() else
                                     "crispasr_connecting")
                            self._overlay.update_asr_device(t(label))
                        return
                    preloaded.shutdown()
                if previous is not None and previous.settings.model_key == native_settings.model_key:
                    if previous.settings != native_settings:
                        previous.update_runtime_settings(native_settings)
                    self._asr_config_key = config_key
                    if self._crispasr_audio_revision != self._audio.source_revision:
                        self._start_crispasr_session()
                    return

                self._asr = CrispASREngine(
                    native_settings, self._on_crispasr_result, self._on_crispasr_connection,
                    on_trigger=self._on_crispasr_trigger,
                )
                self._asr_config_key = config_key
                self._asr_generation += 1
                self._crispasr_audio_revision = None
                if previous is not None:
                    previous.suspend()
                if self._overlay:
                    self._overlay.update_asr_device(f"CrispASR [{native_settings.backend}]")
                self._start_crispasr_session()
        except (TypeError, ValueError, OSError) as error:
            mark(f"FAILED: ASR configuration: {str(error)[:250]}")
            log.warning(f"CrispASR configuration error: {error}")
            if self._asr is None and self._overlay:
                self._overlay.update_asr_device(t("crispasr_disconnected"))
            if self._warning is not None:
                self._warning(t("error_load_asr").format(error=error))

    def _start_crispasr_session(self):
        with self._asr_lock:
            if self._asr is None or not self._running:
                return
            self._asr_generation += 1
            self._crispasr_audio_revision = self._audio.source_revision
            if self._overlay:
                self._overlay.update_asr_device(t("crispasr_connecting"))
                self._overlay.update_monitor(0.0, None)
            self._asr.start(self._asr_generation)

    def _on_crispasr_connection(self, generation, connected):
        with self._asr_lock:
            if not self._is_current_crispasr_session(generation):
                return
            if connected:
                mark("Active ASR/VAD session ready")
            if self._overlay:
                label = "crispasr_connected" if connected else "crispasr_disconnected"
                self._overlay.update_asr_device(t(label))
                if not connected:
                    self._overlay.update_monitor(0.0, None)

    def _is_current_crispasr_session(self, generation):
        return (
            self._asr is not None
            and generation == self._asr_generation
            and self._crispasr_audio_revision == self._audio.source_revision
        )

    def _on_crispasr_trigger(self, generation, reason):
        # Delivered before inference, including when inference returns no text.
        with self._asr_lock:
            if self._accept_asr_results and self._is_current_crispasr_session(generation):
                self._enqueue_asr(_ASRTrigger(generation, reason))

    def _on_crispasr_result(self, generation, text, asr_ms, source_lang, vad_ms, history_text=None,
                            defer_history=False):
        with self._asr_lock:
            if self._accept_asr_results and self._is_current_crispasr_session(generation):
                self._enqueue_asr((generation, text, asr_ms, source_lang, vad_ms,
                                   history_text, defer_history))

    def _on_model_changed(self, model_config: dict):
        settings = self._settings_service.snapshot() if self._settings_service else self._config["translation"]
        translator = prepare_translator(self._config, settings, model_config, Translator)
        self._install_translator(translator, target_language_selection(settings.get("target_language"), model_config))

    def _install_translator(self, translator, target):
        # Preparation, including optional transport imports, already succeeded.
        with self._translation_lock:
            self._target_language = target
            previous = self._translator
            self._translator = translator
            close_previous = previous is not None and previous is not self._active_translator
        if close_previous:
            close_translator(previous)
        mark("Translation client ready")

    def _check_memory_threshold(self, rss_mb: float):
        if self._mem_warned or rss_mb < self._mem_threshold_mb:
            return
        self._mem_warned = True
        log.warning(
            f"Memory ceiling reached: client RSS={rss_mb:.0f}MB "
            f"(threshold {self._mem_threshold_mb}MB). "
            f"Recommend restarting LiveTranslate to free C-side allocator caches."
        )
        if self._mem_warning_callback is not None:
            try:
                self._mem_warning_callback(rss_mb)
            except Exception as e:
                log.warning(f"Memory warning callback failed: {e}")

    def set_memory_warning_callback(self, callback):
        self._mem_warning_callback = callback

    def _log_mem_periodic(self):
        rss_mb = self._mem_proc.memory_info().rss / 1024 / 1024
        delta_mb = rss_mb - self._mem_baseline_mb
        log.info(
            f"MEM[tick] RSS={rss_mb:.1f}MB ({delta_mb:+.1f} since start) "
            f"asr_count={self._asr_count} tl_count={self._translate_count}"
        )
        self._check_memory_threshold(rss_mb)

    def _translate_request(self, translator, text, source_lang, *, remember=True):
        # The FIFO worker is the sole writer. Always charge the client that
        # issued this request, even if the active model changed in flight.
        try:
            if remember:
                return translator.translate(text, source_lang)
            return translator.translate(text, source_lang, remember=False)
        finally:
            prompt, completion = translator.last_usage
            self._total_prompt_tokens += prompt
            self._total_completion_tokens += completion
            self._total_cost += translator.last_cost

    def _publish_stats(self):
        if self._overlay:
            self._overlay.update_stats(self._asr_count, self._translate_count, self._total_prompt_tokens,
                                       self._total_completion_tokens, float(self._total_cost))

    @staticmethod
    def _passthrough(text, source, extra_langs):
        values = {source: text}
        for lang in extra_langs:
            if same_translation_language(source, lang):
                values[lang] = text
        return values

    @staticmethod
    def _translation_error(exc):
        if isinstance(exc, (APITranslationError, TimeoutError, ConnectionError)):
            log.warning("Translate error: %s", exc)
        else:
            log.error("Translate error: %s", exc, exc_info=True)
        return f"[error: {str(exc) or type(exc).__name__}]"

    @staticmethod
    def _caption_translation(translated, warnings):
        # PLaMo falls back to the source on exhausted retries. An actual
        # translation may legitimately equal the source, so use its warning.
        parts = []
        if PLAMO_EMPTY_AFTER_RETRY not in warnings:
            valid = isinstance(translated, str) and translated.strip()
            parts.append(translated if valid else "[error: empty translation]")
        # Keep diagnostics on the affected line even if the primary is hidden.
        parts.extend(f"[error: {reason}]" for reason in warnings)
        return " ".join(parts)

    def _publish_translation(self, msg_id, text, source_lang, translator, target_lang, remember,
                             hide_same_language_subtitles):
        captions = self._subwin if self._subwin and self._subwin.isVisible() else None
        # Match the effective per-ASR source, not the configured source. When
        # the primary target matches, bypass the entire translation job, even
        # when the caption layout requests translation into other languages.
        if same_translation_language(source_lang, target_lang):
            log.info("Same language (%s), no translation", source_lang)
            if self._overlay:
                self._overlay.update_translation(msg_id, "", 0)
            self._publish_stats()
            if not hide_same_language_subtitles and captions and captions.isVisible():
                captions.update_text(text, {}, msg_id=msg_id, original_only=True)
            return

        extra_langs = captions.get_target_languages() if captions else set()
        values = self._passthrough(text, source_lang, extra_langs)
        plamo = getattr(translator, "uses_plamo_gateway", False) is True
        shared = getattr(translator, "uses_shared_source_history", False) is True
        source = normalize_source(text) if shared else text
        diagnostics = []

        try:
            self._wait_translation_ready()
            started = time.perf_counter()
            translated = self._translate_request(translator, source, source_lang, remember=remember)
            elapsed = (time.perf_counter() - started) * 1000
            self._translate_count += 1
            log.info("Translate (%.0fms): %s", elapsed, translated)
            warnings = translator.last_plamo_warnings if plamo else ()
            diagnostics.extend(f"[error: {reason}]" for reason in warnings)
        except Exception as exc:
            error = self._translation_error(exc)
            if self._overlay:
                self._overlay.update_translation(msg_id, error, 0)
            values[target_lang] = values[""] = error
            for lang in extra_langs:
                values.setdefault(lang, error)
        else:
            if self._overlay:
                self._overlay.update_translation(msg_id, translated, elapsed)
            values[target_lang] = values[""] = self._caption_translation(translated, warnings)

        self._publish_stats()
        # Resolve every requested line before starting either caption timer.
        for lang in sorted(extra_langs - values.keys()):
            try:
                self._wait_translation_ready()
                extra = translator.with_target_language(lang)
                translated = self._translate_request(extra, source, source_lang)
                warnings = extra.last_plamo_warnings if plamo else ()
                values[lang] = self._caption_translation(translated, warnings)
                diagnostics.extend(f"[error: {lang}: {reason}]" for reason in warnings)
                log.info("Extra translate [%s]: %s", lang, values[lang])
            except Exception as exc:
                values[lang] = self._translation_error(exc)
                diagnostics.append(f"{lang}: {values[lang]}")
            self._publish_stats()

        if diagnostics and self._overlay:
            self._overlay.update_translation_diagnostics(msg_id, " ".join(diagnostics))
        if captions and captions.isVisible():
            captions.update_text(text, values, msg_id=msg_id)

    @staticmethod
    def _record_source(translator, msg_id, source):
        if getattr(translator, "uses_shared_source_history", False) is True:
            try:
                translator.record_source(source, msg_id)
            except (OSError, ValueError) as exc:
                log.warning("Unable to record source history for segment %s: %s", msg_id, exc)
        else:
            translator.remember_source(source, segment_id=msg_id)

    def _translate_segment(self, msg_id, text, source_lang, history_text=None, defer_generation=None):
        # Resolve the active model once per FIFO job. Never hold the lock during IPC.
        with self._translation_lock:
            translator = self._translator
            self._active_translator = translator
            target_lang = self._target_language
            hide_same_language_subtitles = self._hide_same_language_subtitles
        try:
            shared = getattr(translator, "uses_shared_source_history", False) is True
            self._publish_translation(msg_id, text, source_lang, translator, target_lang,
                                      remember=shared or history_text is None,
                                      hide_same_language_subtitles=hide_same_language_subtitles)
            # Legacy API calls remember successful translations themselves.
            # Periodic previews use "", while endpoints supply the full result.
            source = text if shared and history_text is None else history_text
            if source:
                if defer_generation is not None:
                    return _DeferredSource(defer_generation, translator, msg_id, source)
                self._record_source(translator, msg_id, source)
        finally:
            with self._translation_lock:
                self._active_translator = None
                retired = translator is not self._translator
            if retired:
                translator.close()

    def _wait_translation_ready(self):
        readiness = getattr(self, "translation_readiness", None)
        if readiness is not None and not readiness.wait():
            raise RuntimeError("Local translation model did not become ready")

    def _translation_loop(self):
        # Triggers share the FIFO so the prefix decision follows all translations
        # of its own window and precedes every translation of the next window.
        pending = None
        while (job := self._translation_queue.get()) is not None:
            if isinstance(job, _ASRTrigger):
                if (pending and pending.generation == job.generation and job.reason != "silence"
                        and pending.translator is self._translator):
                    self._record_source(pending.translator, pending.msg_id, pending.text)
                pending = None
                continue
            try:
                pending = self._translate_segment(*job)
            except Exception as exc:
                pending = None
                log.exception("Translation job failed: %s", exc)
                if self._overlay:
                    self._overlay.update_translation(job[0], f"[error: {exc}]", 0)

    def start(self):
        if self._running:
            return
        if self._translator is None:
            raise RuntimeError("Committed translator settings must be published before starting")
        self._asr_queue = queue.Queue()
        self._translation_queue = queue.Queue()
        self._running = True
        self._accept_asr_results = True
        mark("Audio initialization started")
        try:
            audio_ready = self._audio.start()
        except Exception as exc:
            mark(f"FAILED: Audio: {str(exc)[:250]}")
            raise
        else:
            if audio_ready is False:
                mark("FAILED: Audio: neither configured audio stream opened")
            else:
                mark("Audio stream opened")
                mark("Audio ready")
        if (self._asr is None or self._asr.model_ready is None or
                self._crispasr_audio_revision != self._audio.source_revision):
            self._start_crispasr_session()
        self._capture_thread = threading.Thread(
            target=self._capture_loop, daemon=True
        )
        self._asr_thread = threading.Thread(
            target=self._asr_loop, daemon=True
        )
        self._translation_thread = threading.Thread(
            target=self._translation_loop, name="LiveTranslate-Translation", daemon=True
        )
        self._translation_thread.start()
        self._capture_thread.start()
        self._asr_thread.start()
        mark("Pipeline workers ready")
        if self._asr is not None:
            with self._asr_lock:
                ready = self._asr.model_ready
                if ready is not None and ready.is_set():
                    mark("Active ASR/VAD session ready")
        log.info("Pipeline started (capture + ASR + single FIFO translation worker)")

    def stop(self):
        self._running = False
        readiness = getattr(self, "translation_readiness", None)
        if readiness is not None:
            readiness.close()
        preloaded = getattr(self, "_preloaded", None)
        if preloaded is not None:
            preloaded.shutdown()
            self._preloaded = None
        self._audio.stop()
        if self._capture_thread and self._capture_thread.ident is not None:
            self._capture_thread.join(timeout=3)
            self._capture_thread = None

        client = self._asr
        if client is not None:
            if self._overlay:
                self._overlay.update_monitor(0.0, None)
            if self._is_current_crispasr_session(self._asr_generation):
                ready = client.model_ready
                if ready is not None and ready.is_set():
                    while (item := self._audio.get_audio(timeout=0)) is not None:
                        client.feed_audio(item[0])
                    client.finish()
                else:
                    # Never wait ten seconds for an unready model just to
                    # drain PCM that could not have been accepted.
                    client.suspend()
        with self._asr_lock:
            self._accept_asr_results = False
            self._asr_queue.put(None)
        if self._asr_thread and self._asr_thread.ident is not None:
            self._asr_thread.join()
            self._asr_thread = None

        with self._asr_lock:
            self._asr_generation += 1
            self._asr = None
        if client is not None:
            client.shutdown()
        # The ASR producer has finished; drain all accepted translation jobs.
        if self._translation_thread and self._translation_thread.ident is not None:
            self._translation_queue.put(None)
            self._translation_thread.join()
            self._translation_thread = None
        # Only clear after the last accepted segment has finished translating.
        if getattr(self._translator, "uses_shared_source_history", False) is True:
            try:
                self._translator.clear_shared_history()
            except (OSError, ValueError) as error:
                log.warning("Unable to clear managed source history: %s", error)
        if self._translator is not None:
            self._translator.close()
        log.info("Pipeline stopped")

    def _process_segment_text(
        self, text: str, source_lang: str, asr_ms: float = 0, vad_ms: float | None = None,
        history_text: str | None = None, defer_generation: int | None = None,
    ) -> int | None:
        """Send an already transcribed result to the subtitle and translation pipeline."""
        original_text = text.strip()
        # Ignore punctuation/whitespace only for matching; accepted text stays unchanged.
        if not original_text or not any(c.isalnum() for c in original_text):
            return
        content = language_content(original_text)
        # One non-punctuation character or repetitions of that same character.
        if content in ASR_IGNORED_TEXTS or len(set(content)) == 1:
            return

        detected = detect_source_language(content)
        if detected is not None and detected != source_lang:
            log.info("ASR source language override: %s -> %s", source_lang, detected)
            source_lang = detected

        self._asr_count += 1
        self._msg_id += 1
        msg_id = self._msg_id
        timestamp = datetime.now().strftime("%H:%M:%S")
        if history_text is None:
            if vad_ms is not None:
                log.info("VAD segment: %.0f ms", vad_ms)
            log.info("CrispASR [%s] (%.0fms): %s", source_lang, asr_ms, original_text,
                     extra={"asr_result": True})

        if self._overlay:
            self._overlay.add_message(msg_id, timestamp, original_text, source_lang, asr_ms)

        # Only the overlay streams recognition. The FIFO emits one complete
        # subtitle shared by the standalone window and the OBS browser source.
        self._translation_queue.put_nowait((msg_id, original_text, source_lang, history_text, defer_generation))
        return msg_id

    def _capture_loop(self):
        while self._running:
            revision = self._audio.source_revision
            item = self._audio.get_audio(timeout=0.1)
            with self._asr_lock:
                if not self._running or self._asr is None:
                    continue
                if self._crispasr_audio_revision != self._audio.source_revision:
                    self._start_crispasr_session()
                if item is None:
                    continue  # Capture alone fills idle loopback gaps; never duplicate them here.
                # A device change can finish while get_audio is waiting. Keep
                # the new source's first frame and discard in-flight old PCM.
                if getattr(item, "revision", revision) != self._crispasr_audio_revision:
                    continue
                chunk, mic_rms = item
                if len(chunk):
                    self._asr.feed_audio(chunk)
                    if self._overlay:
                        rms = float(np.sqrt(np.mean(chunk**2)))
                        self._overlay.update_monitor(rms, self._asr.vad_reading, mic_rms)

    def _enqueue_asr(self, result):
        self._asr_queue.put_nowait(result)

    def _asr_loop(self):
        while (result := self._asr_queue.get()) is not None:
            with self._asr_lock:
                if isinstance(result, _ASRTrigger):
                    if self._is_current_crispasr_session(result.generation):
                        self._translation_queue.put_nowait(result)
                    continue
                generation, text, asr_ms, source_lang, vad_ms, history_text, defer = result
                if self._is_current_crispasr_session(generation):
                    self._process_segment_text(text, source_lang, asr_ms, vad_ms, history_text,
                                               generation if defer else None)
