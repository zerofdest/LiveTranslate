"""Audio, ASR, serial translation and transcript orchestration."""

from livetranslate.config.defaults import DEFAULT_SOURCE_LANGUAGE, API_MODEL_DEFAULTS, API_TIMEOUT, ASR_IGNORED_TEXTS

import logging
import os
import queue
import threading
import time
import unicodedata
from datetime import datetime

import numpy as np
from PyQt6.QtCore import QTimer

from livetranslate.ui.message_box import SilentMessageBox
from livetranslate.asr.crispasr import ASRSettings, CrispASREngine, SAMPLE_RATE
from livetranslate.audio.capture import AudioCapture
from livetranslate.translation.history import normalize_source
from livetranslate.translation.translator import Translator, RepetitionError, APITranslationError
from livetranslate.translation.prompts import OPENAI_PROFILE, translation_prompts
from livetranslate.storage.transcripts import TranscriptWriter
from livetranslate.paths import TRANSCRIPT_DIR
from livetranslate.ui.overlay import SubtitleOverlay
from livetranslate.ui.subtitle_window import SubtitleWindow
from livetranslate.ui.settings.panel import ControlPanel
from livetranslate.i18n import t, target_language_selection
from livetranslate.asr.local_settings import CRISPASR_SETTINGS
from livetranslate.startup import gui_step, mark


log = logging.getLogger("LiveTranslate")


class LiveTranslateApp:
    def __init__(self, config):
        self._config = config
        self._running = False
        self._runtime_settings = {}

        mark("Audio device initialization started")
        self._audio = AudioCapture(
            device=config["audio"].get("device"),
            sample_rate=config["audio"]["sample_rate"],
            chunk_duration=config["audio"]["chunk_duration"],
        )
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
        # The initial SettingsService publication selects the committed model
        # before start(); do not construct an unused default API client.
        self._translator = None
        self._active_translator = None
        self._overlay = None
        self._subwin = None
        self._panel = None
        self._settings_service = None
        self._capture_thread = None
        self._asr_thread = None
        self._asr_queue = queue.Queue()
        self._translation_queue = queue.Queue()
        self._translation_lock = threading.Lock()
        self._translation_thread = None

        self._transcript = TranscriptWriter(TRANSCRIPT_DIR)

        # Memory diagnostic state
        import psutil
        self._mem_proc = psutil.Process(os.getpid())
        self._mem_baseline_mb = self._mem_proc.memory_info().rss / 1024 / 1024
        self._mem_periodic_timer = None
        self._mem_threshold_mb = 4096
        self._mem_warned = False
        self._mem_warning_callback = None

        self._asr_count = 0
        self._translate_count = 0
        self._total_prompt_tokens = 0
        self._total_completion_tokens = 0
        self._input_price = 0.0
        self._output_price = 0.0
        self._msg_id = 0

    def set_overlay(self, overlay: SubtitleOverlay):
        self._overlay = overlay

    def set_subtitle_window(self, subwin: SubtitleWindow):
        self._subwin = subwin

    def set_panel(self, panel: ControlPanel):
        self._panel = panel

    def adopt_preloaded(self, engine):
        # No PCM is fed before start(). The initial settings publication
        # attaches the already-loading session to the selected audio source.
        self._preloaded = engine

    def bind_settings(self, service):
        self._settings_service = service
        service.settings_changed.connect(self._on_settings_changed)
        service.model_changed.connect(self._on_model_changed)

    def _on_settings_changed(self, settings):
        gui_step("Runtime settings received")
        previous = self._runtime_settings
        def changed(key):
            return key in settings and (key not in previous or previous[key] != settings[key])

        audio_changed = changed("audio_device") or changed("mic_device")
        if changed("style") and self._overlay:
            self._overlay.apply_style(settings["style"])
        gui_step("Runtime overlay style applied")
        if changed("audio_device"):
            self._audio.set_device(settings["audio_device"])
        if changed("mic_device"):
            self._audio.set_mic_device(settings["mic_device"])
        gui_step("Runtime audio settings applied")
        if not previous or audio_changed or any(changed(key) for key in (
                "asr_language", CRISPASR_SETTINGS, "save_asr_audio")):
            self._configure_crispasr(settings)
        gui_step("Runtime ASR configured")
        if changed("target_language"):
            with self._translation_lock:
                self._target_language = settings["target_language"]
                if self._translator:
                    self._translator.set_target_language(self._target_language)
        if changed("timeout") and self._translator:
            self._translator.set_timeout(settings["timeout"])
        gui_step("Runtime translator settings applied")
        if changed("auto_save_transcript"):
            self._transcript.set_enabled(settings["auto_save_transcript"])
        self._runtime_settings = settings
        gui_step("Runtime transcript preference applied")

    def _configure_crispasr(self, settings):
        asr_config = self._config["asr"]
        try:
            if self._config["audio"]["sample_rate"] != SAMPLE_RATE:
                raise ValueError("CrispASR requires audio.sample_rate to be 16000")
            local_settings = settings.get(CRISPASR_SETTINGS) or {}
            source_language = settings.get("asr_language", asr_config.get("language", DEFAULT_SOURCE_LANGUAGE))
            save_asr_audio = settings.get("save_asr_audio") is True
            config_key = (local_settings, source_language, save_asr_audio)
            if self._asr is not None and self._asr_config_key == config_key:
                native_settings = self._asr.settings
            else:
                native_settings = ASRSettings.from_settings(
                    local_settings, source_language, save_asr_audio=save_asr_audio,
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
            SilentMessageBox.warning(
                self._panel, t("error_title"), t("error_load_asr").format(error=error),
            )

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

    def _on_crispasr_result(self, generation, text, asr_ms, source_lang, vad_ms, history_text=None):
        with self._asr_lock:
            if self._accept_asr_results and self._is_current_crispasr_session(generation):
                self._enqueue_asr((generation, text, asr_ms, source_lang, vad_ms, history_text))

    def _on_model_changed(self, model_config: dict):
        log.info(
            f"Switching translator: {model_config['name']} ({model_config['model']})"
        )
        settings = self._settings_service.select("target_language", "translation_prompts", "timeout") if self._settings_service else self._config["translation"]
        selected = target_language_selection(settings.get("target_language", self._target_language), model_config)
        profile = model_config.get("prompt_profile", OPENAI_PROFILE)
        prompt = translation_prompts(settings)[profile]
        timeout = settings.get("timeout", API_TIMEOUT)
        translator = Translator(
            api_base=model_config["api_base"],
            api_key=model_config["api_key"],
            model=model_config["model"],
            target_language=selected,
            max_tokens=self._config["translation"]["max_tokens"],
            temperature=self._config["translation"]["temperature"],
            system_prompt=prompt,
            prompt_profile=profile,
            proxy=model_config.get("proxy", API_MODEL_DEFAULTS["proxy"]),
            **({"no_system_role": model_config.get("no_system_role", API_MODEL_DEFAULTS["no_system_role"])}
               if profile == OPENAI_PROFILE else {}),
            thinking_style=model_config.get("thinking_style", API_MODEL_DEFAULTS["thinking_style"]),
            json_response=model_config.get("json_response", API_MODEL_DEFAULTS["json_response"]),
            timeout=timeout,
            overrides=model_config.get("overrides"),
            extra_body=model_config.get("extra_body"),
            shared_source_history=model_config.get("shared_source_history", False),
        )
        context_turns = model_config.get("context_turns", API_MODEL_DEFAULTS["context_turns"])
        translator.set_context_turns(context_turns)
        with self._translation_lock:
            self._target_language = selected
            previous = self._translator
            self._translator = translator
            close_previous = previous is not None and previous is not self._active_translator
        if close_previous:
            previous.close()
        mark("Translation client ready")
        self._input_price = model_config.get("input_price", API_MODEL_DEFAULTS["input_price"])
        self._output_price = model_config.get("output_price", API_MODEL_DEFAULTS["output_price"])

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

    def _compute_cost(self):
        if self._input_price > 0 or self._output_price > 0:
            return (self._total_prompt_tokens * self._input_price +
                    self._total_completion_tokens * self._output_price) / 1_000_000
        return 0.0

    def _translate_primary(self, msg_id, text, source_lang, translator, target_lang, extra_langs, remember):
        """Translate the completed ASR segment and publish its final translation."""
        plamo = getattr(translator, "uses_plamo_gateway", False) is True
        diagnostics = []
        try:
            tl_start = time.perf_counter()
            translated = (translator.translate(text, source_lang) if remember else
                          translator.translate(text, source_lang, remember=False))
            if plamo:
                diagnostics = list(translator.last_plamo_warnings)
            tl_ms = (time.perf_counter() - tl_start) * 1000
            self._translate_count += 1
            pt, ct = translator.last_usage
            self._total_prompt_tokens += pt
            self._total_completion_tokens += ct
            cost = self._compute_cost()
            log.info(f"Translate ({tl_ms:.0f}ms): {translated}")
            if translated:
                self._transcript.write_translation(msg_id, translated)
            else:
                self._transcript.finalize_no_translation(msg_id)
            if self._overlay:
                self._overlay.update_translation(msg_id, translated, tl_ms)
                if diagnostics:
                    self._overlay.update_translation_diagnostics(msg_id, " ".join(
                        f"[error: {reason}]" for reason in diagnostics))
                self._overlay.update_stats(
                    self._asr_count,
                    self._translate_count,
                    self._total_prompt_tokens,
                    self._total_completion_tokens,
                    cost,
                )
            if self._subwin and self._subwin.isVisible() and translated:
                tl_dict = {source_lang: text, target_lang: translated, "": translated}
                if extra_langs:
                    extra_diagnostics = self._translate_extra_langs(
                        text, source_lang, extra_langs, tl_dict, translator)
                    if extra_diagnostics and self._overlay:
                        self._overlay.update_translation_diagnostics(msg_id, " ".join(
                            f"[error: {reason}]" for reason in diagnostics + extra_diagnostics))
                self._subwin.update_text(text, tl_dict)
        except RepetitionError:
            log.warning("Repetition loop detected, model may not support structured output well")
            self._transcript.finalize_no_translation(msg_id)
            if self._overlay:
                self._overlay.update_translation(
                    msg_id, f"[{t('error_repetition')}]", 0
                )
                if plamo and translator.last_plamo_warnings:
                    self._overlay.update_translation_diagnostics(msg_id, " ".join(
                        f"[error: {reason}]" for reason in translator.last_plamo_warnings))
        except Exception as e:
            if isinstance(e, (APITranslationError, TimeoutError, ConnectionError)):
                log.warning(f"Translate error: {e}")
            else:
                log.error(f"Translate error: {e}", exc_info=True)
            self._transcript.finalize_no_translation(msg_id)
            if self._overlay:
                self._overlay.update_translation(msg_id, f"[error: {e}]", 0)

    def _translate_extra_langs(self, text, source_lang, extra_langs, tl_dict, translator):
        """Translate each additional subtitle language sequentially."""
        plamo = getattr(translator, "uses_plamo_gateway", False) is True
        diagnostics = []
        for lang in sorted(extra_langs):
            try:
                extra = translator.with_target_language(lang)
                result = extra.translate(text, source_lang)
                if plamo:
                    diagnostics.extend(f"{lang}: {reason}" for reason in extra.last_plamo_warnings)
                tl_dict[lang] = result
                log.info(f"Extra translate [{lang}]: {result}")
            except Exception as e:
                if isinstance(e, (APITranslationError, TimeoutError, ConnectionError)):
                    log.warning(f"Extra translate error: {e}")
                else:
                    log.error(f"Extra translate error: {e}", exc_info=True)
                if plamo:
                    diagnostics.append(f"{lang}: {e}")
        return diagnostics

    def _translate_segment(self, msg_id, text, source_lang, history_text=None):
        # Periodic results supply their own history text. An empty string is
        # a preview. None retains the history behavior of legacy ASR results.
        # Resolve the active model and target once when this queued segment starts.
        # Never hold this lock during IPC or inference.
        with self._translation_lock:
            translator = self._translator
            self._active_translator = translator
            target_lang = self._target_language
            plamo = getattr(translator, "uses_plamo_gateway", False) is True
        try:
            shared = getattr(translator, "uses_shared_source_history", False) is True
            if shared:
                text = normalize_source(text)
            try:
                self._publish_translation(msg_id, text, source_lang, translator, target_lang,
                                          plamo, remember=shared or history_text is None)
            finally:
                # Primary and extra requests must see the same prior history.
                # Append after both even if the translation failed or was skipped.
                source = text if history_text is None else history_text
                if shared and source:
                    try:
                        translator.record_source(source, msg_id)
                    except (OSError, ValueError) as exc:
                        log.warning("Unable to record source history for segment %s: %s", msg_id, exc)
                elif history_text:
                    translator.remember_source(history_text)
        finally:
            with self._translation_lock:
                self._active_translator = None
                retired = translator is not self._translator
            if retired:
                translator.close()

    def _publish_translation(self, msg_id, text, source_lang, translator, target_lang, plamo, remember):
        extra_langs = set()
        if self._subwin and self._subwin.isVisible():
            extra_langs = self._subwin.get_target_languages() - {target_lang, source_lang}

        if source_lang == target_lang and not plamo:
            log.info(f"Same language ({source_lang}), no translation")
            self._transcript.finalize_no_translation(msg_id)
            if self._overlay:
                self._overlay.update_translation(msg_id, "", 0)
                self._overlay.update_stats(self._asr_count, self._translate_count, self._total_prompt_tokens, self._total_completion_tokens, self._compute_cost())
            if self._subwin and self._subwin.isVisible():
                tl_dict = {target_lang: text, "": text}
                self._translate_extra_langs(text, source_lang, extra_langs, tl_dict, translator)
                self._subwin.update_text(text, tl_dict)
        else:
            self._translate_primary(msg_id, text, source_lang, translator, target_lang, extra_langs, remember)

    def _translation_loop(self):
        """One FIFO consumer; finish a whole segment before taking the next."""
        while (job := self._translation_queue.get()) is not None:
            try:
                readiness = getattr(self, "translation_readiness", None)
                if readiness is not None and not readiness.wait():
                    raise RuntimeError("Local translation model did not become ready")
                self._translate_segment(*job)
            except Exception as e:
                log.error(f"Translation job failed: {e}", exc_info=True)
                self._transcript.finalize_no_translation(job[0])
                if self._overlay:
                    self._overlay.update_translation(job[0], f"[error: {e}]", 0)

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
        # Periodic memory snapshot every 30s
        if self._mem_periodic_timer is None:
            self._mem_periodic_timer = QTimer()
            self._mem_periodic_timer.timeout.connect(self._log_mem_periodic)
            self._mem_periodic_timer.start(30000)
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
        if self._capture_thread:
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
        if self._asr_thread:
            self._asr_thread.join()
            self._asr_thread = None

        with self._asr_lock:
            self._asr_generation += 1
            self._asr = None
        if client is not None:
            client.shutdown()
        # The ASR producer has finished; drain all accepted translation jobs.
        if self._translation_thread:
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
        self._transcript.close()
        if self._mem_periodic_timer is not None:
            self._mem_periodic_timer.stop()
            self._mem_periodic_timer = None
        log.info("Pipeline stopped")

    def _process_segment_text(
        self, text: str, source_lang: str, asr_ms: float = 0, vad_ms: float | None = None,
        history_text: str | None = None,
    ):
        """Send an already transcribed result to the subtitle and translation pipeline."""
        original_text = text.strip()
        # Ignore punctuation/whitespace only for matching; accepted text stays unchanged.
        if not original_text or not any(c.isalnum() for c in original_text):
            return
        content = "".join(c for c in original_text
                          if not c.isspace() and not unicodedata.category(c).startswith("P"))
        # One non-punctuation character or repetitions of that same character.
        if content in ASR_IGNORED_TEXTS or len(set(content)) == 1:
            return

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
        self._transcript.write_original(msg_id, timestamp, original_text)

        # Include same-language segments so transcript and subtitle completion
        # cannot overtake an earlier translation. Never wait for inference here.
        self._translation_queue.put_nowait((msg_id, original_text, source_lang, history_text))

    def _capture_loop(self):
        while self._running:
            generation = self._asr_generation
            item = self._audio.get_audio(timeout=0.1)
            with self._asr_lock:
                if not self._running or self._asr is None or generation != self._asr_generation:
                    continue
                if self._crispasr_audio_revision != self._audio.source_revision:
                    self._start_crispasr_session()
                    continue
                if item is None:
                    continue  # Capture alone fills idle loopback gaps; never duplicate them here.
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
            generation, text, asr_ms, source_lang, vad_ms, history_text = result
            with self._asr_lock:
                if self._is_current_crispasr_session(generation):
                    self._process_segment_text(text, source_lang, asr_ms, vad_ms, history_text)


