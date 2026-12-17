"""
LiveTranslate - Real-time translation using WASAPI loopback and CrispASR.
"""

import sys
import signal
import logging
import threading
import queue
import os
import yaml
import time
import numpy as np
from pathlib import Path
from datetime import datetime

from websockets.exceptions import InvalidURI

from asr_crispasr import CrispASREngine, DEFAULT_CRISPASR_URL, SAMPLE_RATE
from audio_capture import AudioCapture
from translator import Translator, RepetitionError, OPENAI_PROFILE, translation_prompts
from llama_config import LOCAL_BACKEND, local_model_config
from transcript_writer import TranscriptWriter

from PyQt6.QtWidgets import QApplication, QSystemTrayIcon, QMenu, QDialog, QMessageBox
from PyQt6.QtGui import (
    QAction,
    QActionGroup,
    QIcon,
    QPixmap,
    QPainter,
    QColor,
    QFont,
    QFontDatabase,
)
from PyQt6.QtCore import QTimer, Qt, QTranslator, QLibraryInfo

from subtitle_overlay import SubtitleOverlay
from subtitle_window import SubtitleWindow
from log_window import LogWindow
from control_panel import (
    ControlPanel,
    SETTINGS_FILE,
    _load_saved_settings,
    _save_settings,
)
from dialogs import ModelEditDialog
from launch_livetranslate import LAUNCHED_ENV, RESTART_EXIT_CODE, restart_after_exit
from i18n import (
    t, set_lang, get_lang, SOURCE_LANGUAGES, UI_LANGUAGES, DEFAULT_TARGET_LANGUAGE,
    target_languages_for_model, target_language_selection,
)


def setup_logging():
    log_dir = Path(__file__).parent / "logs"
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / f"livetrans_{datetime.now():%Y%m%d_%H%M%S}.log"

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)

    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    file_handler.setFormatter(fmt)
    console_handler.setFormatter(fmt)

    logging.basicConfig(level=logging.DEBUG, handlers=[file_handler, console_handler])

    for noisy in (
        "httpcore",
        "httpx",
        "openai",
        "websockets",
    ):
        logging.getLogger(noisy).setLevel(logging.WARNING)

    logging.info(f"Log file: {log_file}")

    logging.getLogger().setLevel(logging.WARNING)
    logging.getLogger("LiveTranslate").setLevel(logging.DEBUG)

    _logger = logging.getLogger("LiveTranslate")

    def _excepthook(exc_type, exc_value, exc_tb):
        _logger.critical("Uncaught exception", exc_info=(exc_type, exc_value, exc_tb))
        sys.__excepthook__(exc_type, exc_value, exc_tb)

    sys.excepthook = _excepthook

    def _thread_excepthook(args):
        _logger.critical(
            f"Uncaught exception in thread {args.thread}",
            exc_info=(args.exc_type, args.exc_value, args.exc_traceback),
        )

    threading.excepthook = _thread_excepthook

    return _logger


log = logging.getLogger("LiveTranslate")


def create_app_icon() -> QIcon:
    pix = QPixmap(64, 64)
    pix.fill(QColor(0, 0, 0, 0))
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setBrush(QColor(60, 130, 240))
    p.setPen(Qt.PenStyle.NoPen)
    p.drawRoundedRect(4, 4, 56, 56, 12, 12)
    p.setPen(QColor(255, 255, 255))
    p.setFont(QFont("Consolas", 28, QFont.Weight.Bold))
    p.drawText(pix.rect(), Qt.AlignmentFlag.AlignCenter, "LT")
    p.end()
    return QIcon(pix)


def load_config():
    config_path = Path(__file__).parent / "config.yaml"
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


class LiveTranslateApp:
    def __init__(self, config):
        self._config = config
        self._running = False
        self._paused = False

        self._audio = AudioCapture(
            device=config["audio"].get("device"),
            sample_rate=config["audio"]["sample_rate"],
            chunk_duration=config["audio"]["chunk_duration"],
        )
        self._asr = None
        self._asr_lock = threading.RLock()
        self._asr_generation = 0
        self._accept_asr_results = False
        self._crispasr_audio_revision = None
        self._target_language = target_language_selection(config["translation"]["target_language"])
        self._translator = Translator(
            api_base=config["translation"]["api_base"],
            api_key=config["translation"]["api_key"],
            model=config["translation"]["model"],
            target_language=self._target_language,
            max_tokens=config["translation"]["max_tokens"],
            temperature=config["translation"]["temperature"],
            system_prompt=translation_prompts(config["translation"])[OPENAI_PROFILE],
        )
        self._translator.set_context_turns(
            config["translation"].get("context_window", 0)
        )
        self._overlay = None
        self._subwin = None
        self._panel = None
        self._capture_thread = None
        self._asr_thread = None
        self._asr_queue = queue.Queue()
        self._translation_queue = queue.Queue()
        self._translation_thread = None

        self._transcript = TranscriptWriter(Path(__file__).parent / "transcripts")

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
        panel.settings_changed.connect(self._on_settings_changed)
        panel.model_changed.connect(self._on_model_changed)
        panel.models_list_changed.connect(self._on_models_list_changed)

    def _on_models_list_changed(self, models: list, active_idx: int):
        if self._overlay:
            self._overlay.set_models(models, active_idx)

    def _on_settings_changed(self, settings):
        if "style" in settings and self._overlay:
            self._overlay.apply_style(settings["style"])
        if "audio_device" in settings:
            self._audio.set_device(settings["audio_device"])
        if "mic_device" in settings:
            self._audio.set_mic_device(settings["mic_device"])
        self._configure_crispasr(settings)
        if "target_language" in settings:
            self._target_language = settings["target_language"]
            if self._translator:
                self._translator.set_target_language(self._target_language)
            if self._overlay:
                self._overlay.set_target_language(self._target_language)
            if self._panel:
                self._panel.update_subtitle_target_language(self._target_language)
        if "timeout" in settings and self._translator:
            self._translator.set_timeout(settings["timeout"])
        if "auto_save_transcript" in settings:
            self._transcript.set_enabled(settings["auto_save_transcript"])

    def _configure_crispasr(self, settings):
        asr_config = self._config["asr"]
        url = settings.get("crispasr_url") or asr_config.get("crispasr_url") or DEFAULT_CRISPASR_URL
        max_seconds = settings.get("max_speech_duration", asr_config["max_speech_duration"])

        try:
            if self._config["audio"]["sample_rate"] != SAMPLE_RATE:
                raise ValueError("CrispASR requires audio.sample_rate to be 16000")
            with self._asr_lock:
                previous = self._asr
                if previous is not None and previous.url == url:
                    previous.set_max_speech_duration(max_seconds)
                    if self._crispasr_audio_revision != self._audio.source_revision:
                        self._start_crispasr_session()
                    return

                self._asr = CrispASREngine(
                    url, max_seconds, self._on_crispasr_result, self._on_crispasr_connection,
                )
                self._asr_generation += 1
                self._crispasr_audio_revision = None
                if previous is not None:
                    previous.suspend()
                if self._overlay:
                    self._overlay.update_asr_device(f"CrispASR [{url}]")
                self._start_crispasr_session()
        except (InvalidURI, TypeError, ValueError) as error:
            log.warning(f"CrispASR configuration error: {error}")
            if self._asr is None and self._overlay:
                self._overlay.update_asr_device(t("crispasr_disconnected"))
            QMessageBox.warning(
                self._panel, t("error_title"), t("error_load_asr").format(error=error),
            )

    def _start_crispasr_session(self):
        with self._asr_lock:
            if self._asr is None or not self._running or self._paused:
                return
            self._asr_generation += 1
            self._crispasr_audio_revision = self._audio.source_revision
            if self._overlay:
                self._overlay.update_asr_device(t("crispasr_connecting"))
                self._overlay.update_monitor(0.0, None)
            self._asr.start(self._asr_generation)

    def _on_crispasr_connection(self, generation, connected):
        with self._asr_lock:
            if self._overlay and self._is_current_crispasr_session(generation):
                label = "crispasr_connected" if connected else "crispasr_disconnected"
                self._overlay.update_asr_device(t(label))

    def _is_current_crispasr_session(self, generation):
        return (
            self._asr is not None
            and generation == self._asr_generation
            and not self._paused
            and self._crispasr_audio_revision == self._audio.source_revision
        )

    def _on_crispasr_result(self, generation, text, asr_ms):
        with self._asr_lock:
            if self._accept_asr_results and self._is_current_crispasr_session(generation):
                self._enqueue_asr((generation, text, asr_ms))

    def _on_target_language_changed(self, lang: str):
        self._target_language = lang
        log.info(f"Target language: {lang}")
        if self._translator:
            self._translator.set_target_language(lang)
        if self._panel:
            settings = self._panel.get_settings()
            settings["target_language"] = lang
            self._panel._current_settings["target_language"] = lang
            self._panel.update_subtitle_target_language(lang)
            from control_panel import _save_settings

            _save_settings(settings)

    def _on_model_changed(self, model_config: dict):
        log.info(
            f"Switching translator: {model_config['name']} ({model_config['model']})"
        )
        if self._overlay:
            self._overlay.set_target_model(model_config)
        selected = target_language_selection(self._target_language, model_config)
        if selected != self._target_language:
            self._on_target_language_changed(selected)
        profile = model_config.get("prompt_profile", OPENAI_PROFILE)
        settings = self._panel.get_settings() if self._panel else self._config["translation"]
        prompt = translation_prompts(settings)[profile]
        timeout = 10
        if self._panel:
            timeout = self._panel.get_settings().get("timeout", 10)
        self._translator = Translator(
            api_base=model_config["api_base"],
            api_key=model_config["api_key"],
            model=model_config["model"],
            target_language=self._target_language,
            max_tokens=self._config["translation"]["max_tokens"],
            temperature=self._config["translation"]["temperature"],
            system_prompt=prompt,
            prompt_profile=profile,
            proxy=model_config.get("proxy", "none"),
            **({"no_system_role": model_config.get("no_system_role", False)}
               if profile == OPENAI_PROFILE else {}),
            no_think=model_config.get("no_think", True),
            thinking_style=model_config.get("thinking_style"),
            json_response=model_config.get("json_response", False),
            timeout=timeout,
            overrides=model_config.get("overrides"),
            extra_body=model_config.get("extra_body"),
        )
        # Older API model records omitted this key when the UI showed zero.
        context_turns = model_config.get("context_turns", 0)
        self._translator.set_context_turns(context_turns)
        self._input_price = model_config.get("input_price", 0)
        self._output_price = model_config.get("output_price", 0)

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

    def _translate_primary(self, msg_id, text, source_lang, translator, target_lang, extra_langs):
        """Translate the completed ASR segment and publish its final translation."""
        plamo = getattr(translator, "uses_plamo_gateway", False) is True
        diagnostics = []
        try:
            tl_start = time.perf_counter()
            translated = translator.translate(text, source_lang)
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
            import openai
            if isinstance(e, (openai.APIConnectionError, openai.APITimeoutError,
                              openai.AuthenticationError, openai.APIStatusError,
                              TimeoutError, ConnectionError)):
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
                import openai
                if isinstance(e, (openai.APIConnectionError, openai.APITimeoutError,
                                  openai.AuthenticationError, openai.APIStatusError,
                                  TimeoutError, ConnectionError)):
                    log.warning(f"Extra translate error: {e}")
                else:
                    log.error(f"Extra translate error: {e}", exc_info=True)
                if plamo:
                    diagnostics.append(f"{lang}: {e}")
        return diagnostics

    def _translate_segment(self, msg_id, text, source_lang):
        # Resolve the active model and target once when this queued segment starts.
        translator = self._translator
        target_lang = self._target_language
        extra_langs = set()
        if self._subwin and self._subwin.isVisible():
            extra_langs = self._subwin.get_target_languages() - {target_lang, source_lang}

        # Write the current source immediately before its first request. Waiting
        # in the FIFO prevents a newer ASR segment from replacing the last line.
        plamo = getattr(translator, "uses_plamo_gateway", False) is True
        if plamo:
            text = translator.record_plamo_source(text)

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
            self._translate_primary(msg_id, text, source_lang, translator, target_lang, extra_langs)

    def _translation_loop(self):
        """One FIFO consumer; finish a whole segment before taking the next."""
        while (job := self._translation_queue.get()) is not None:
            try:
                self._translate_segment(*job)
            except Exception as e:
                log.error(f"Translation job failed: {e}", exc_info=True)
                self._transcript.finalize_no_translation(job[0])
                if self._overlay:
                    self._overlay.update_translation(job[0], f"[error: {e}]", 0)

    def start(self):
        if self._running:
            return
        self._asr_queue = queue.Queue()
        self._translation_queue = queue.Queue()
        self._running = True
        self._paused = False
        self._accept_asr_results = True
        self._audio.start()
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
        # Periodic memory snapshot every 30s
        if self._mem_periodic_timer is None:
            self._mem_periodic_timer = QTimer()
            self._mem_periodic_timer.timeout.connect(self._log_mem_periodic)
            self._mem_periodic_timer.start(30000)
        log.info("Pipeline started (capture + ASR + single FIFO translation worker)")

    def stop(self):
        self._running = False
        self._audio.stop()
        if self._capture_thread:
            self._capture_thread.join(timeout=3)
            self._capture_thread = None

        client = self._asr
        if client is not None:
            if self._overlay:
                self._overlay.update_monitor(0.0, None)
            if self._is_current_crispasr_session(self._asr_generation):
                while (item := self._audio.get_audio(timeout=0)) is not None:
                    client.feed_audio(item[0])
                client.finish()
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
        self._transcript.close()
        if self._mem_periodic_timer is not None:
            self._mem_periodic_timer.stop()
            self._mem_periodic_timer = None
        log.info("Pipeline stopped")

    def pause(self):
        with self._asr_lock:
            self._paused = True
            self._asr_generation += 1
            if self._asr is not None:
                self._asr.suspend()
        if self._overlay:
            self._overlay.update_monitor(0.0, None)
        log.info("Pipeline paused")

    def resume(self):
        with self._asr_lock:
            if not self._paused:
                return
            self._audio.discard_pending_audio()
            self._paused = False
            self._start_crispasr_session()
        log.info("Pipeline resumed")

    def _process_segment_text(
        self, text: str, source_lang: str, asr_ms: float = 0
    ):
        """Send an already transcribed result to the subtitle and translation pipeline."""
        original_text = text.strip()
        if not original_text or not any(c.isalnum() for c in original_text):
            return

        self._asr_count += 1
        self._msg_id += 1
        msg_id = self._msg_id
        timestamp = datetime.now().strftime("%H:%M:%S")
        log.info(f"CrispASR [{source_lang}] ({asr_ms:.0f}ms): {original_text}")

        if self._overlay:
            self._overlay.add_message(msg_id, timestamp, original_text, source_lang, asr_ms)
        self._transcript.write_original(msg_id, timestamp, original_text)

        # Include same-language segments so transcript and subtitle completion
        # cannot overtake an earlier translation. Never wait for inference here.
        self._translation_queue.put_nowait((msg_id, original_text, source_lang))

    def _capture_loop(self):
        sample_rate = self._config["audio"]["sample_rate"]
        while self._running:
            generation = self._asr_generation
            before_capture = time.monotonic()
            item = self._audio.get_audio(timeout=0.1)
            with self._asr_lock:
                if not self._running or self._paused or self._asr is None or generation != self._asr_generation:
                    continue
                if self._crispasr_audio_revision != self._audio.source_revision:
                    self._start_crispasr_session()
                    continue
                if item is None:
                    # Keep the server's audio clock moving through capture underruns.
                    elapsed = min(0.2, time.monotonic() - before_capture)
                    item = np.zeros(round(elapsed * sample_rate), dtype=np.float32), None
                chunk, mic_rms = item
                if len(chunk):
                    self._asr.feed_audio(chunk)
                    if self._overlay:
                        rms = float(np.sqrt(np.mean(chunk**2)))
                        self._overlay.update_monitor(rms, self._asr.vad_status, mic_rms)

    def _enqueue_asr(self, result):
        self._asr_queue.put_nowait(result)

    def _asr_loop(self):
        while (result := self._asr_queue.get()) is not None:
            generation, text, asr_ms = result
            with self._asr_lock:
                if self._is_current_crispasr_session(generation):
                    source_lang = (
                        self._panel.get_settings().get("asr_language", "auto")
                        if self._panel else self._config["asr"].get("language", "auto")
                    )
                    self._process_segment_text(text, source_lang, asr_ms)


def main():
    setup_logging()
    log.info("LiveTranslate starting...")
    config = load_config()
    saved = _load_saved_settings()

    _active_idx = (saved or {}).get("active_model", 0)
    _models = (saved or {}).get("models", [])
    if 0 <= _active_idx < len(_models):
        _m = _models[_active_idx]
        _model_info = f"{_m.get('name', '?')} ({_m.get('model', '?')})"
    else:
        _model_info = f"{config['translation']['model']} (default)"
    log.info(f"Config loaded: ASR=CrispASR, Translator={_model_info}")

    # Apply UI language before creating any widgets
    if saved and saved.get("ui_lang"):
        set_lang(saved["ui_lang"])

    os.environ["QT_LOGGING_RULES"] = (
        "qt.text.font.db=false;qt.qpa.fonts.warning=false"
    )
    app = QApplication(sys.argv)
    # Load the matching Qt catalog for standard dialogs and controls.
    qt_catalog = {"ja": "qtbase_ja", "zh_TW": "qtbase_zh_TW"}.get(get_lang())
    qt_translator = QTranslator(app)
    if qt_catalog and qt_translator.load(
        qt_catalog, QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
    ):
        app.installTranslator(qt_translator)
    app.setQuitOnLastWindowClosed(False)
    # Pin a guaranteed TrueType UI font to avoid DirectWrite failures on the
    # legacy "MS Sans Serif" bitmap font Windows may resolve as the default
    if "Segoe UI" in QFontDatabase.families():
        app.setFont(QFont("Segoe UI", 9))
    _app_icon = create_app_icon()
    app.setWindowIcon(_app_icon)

    if not SETTINGS_FILE.exists():
        saved = {}
        _save_settings(saved)
        info = QMessageBox(
            QMessageBox.Icon.Information,
            t("window_setup"),
            t("setup_crispasr_api_hint"),
        )
        info.exec()

        dlg = ModelEditDialog(None, {
            "name": "hunyuan-mt-chimera-7b",
            "api_base": "http://127.0.0.1:1234/v1",
            "api_key": "sk-lm-tHzDfNGm:dgxlip7eebn3HIMxivqN",
            "model": "hunyuan-mt-chimera-7b",
        })
        dlg.setWindowTitle(t("setup_api_title"))
        if dlg.exec() == QDialog.DialogCode.Accepted:
            data = dlg.get_data()
            if data.get("api_key"):
                saved["models"] = [data]
                saved["active_model"] = 0
                _save_settings(saved)
                log.info(f"Translation API configured: {data['name']}")
        # If user skips, ControlPanel will create default placeholder from config.yaml

    log_window = LogWindow()
    log_handler = log_window.get_handler()
    logging.getLogger().addHandler(log_handler)

    panel = ControlPanel(config, saved_settings=saved)

    overlay = SubtitleOverlay(config["subtitle"])
    if saved:
        ox = saved.get("overlay_x")
        oy = saved.get("overlay_y")
        ow = saved.get("overlay_w")
        oh = saved.get("overlay_h")
        if ox is not None and oy is not None:
            if SubtitleWindow._is_pos_visible(ox, oy):
                overlay.move(ox, oy)
            else:
                screen = QApplication.primaryScreen()
                geo = screen.availableGeometry()
                overlay.move(geo.right() - overlay.width() - 20, geo.bottom() - overlay.height() - 60)
        if ow and oh:
            overlay.resize(ow, oh)
    overlay.show()

    # Subtitle window
    subwin_cfg = panel.get_settings().get("subtitle_mode")
    subwin = SubtitleWindow(subwin_cfg)
    subwin_was_enabled = (subwin_cfg or {}).get("enabled", False)

    live_trans = LiveTranslateApp(config)
    live_trans.set_overlay(overlay)
    live_trans.set_subtitle_window(subwin)
    live_trans.set_panel(panel)

    def _deferred_init():
        panel._apply_settings()
        models = panel.get_settings().get("models", [])
        active_idx = panel.get_settings().get("active_model", 0)
        if panel.get_settings().get("translation_backend") == LOCAL_BACKEND:
            overlay.set_models([local_model_config(panel.get_settings())], 0)
        else:
            overlay.set_models(models, active_idx)
        target = panel.get_settings().get("target_language", DEFAULT_TARGET_LANGUAGE)
        overlay.set_target_language(target)
        _sync_asr_language_controls()
        style = panel.get_settings().get("style")
        if style:
            overlay.apply_style(style)
        active_model = panel.get_active_model()
        if active_model:
            live_trans._on_model_changed(active_model)

    QTimer.singleShot(100, _deferred_init)

    tray = QSystemTrayIcon()
    tray.setToolTip(t("tray_tooltip"))
    tray.setIcon(_app_icon)

    menu = QMenu()

    # --- Pause / Resume toggle ---
    pause_action = QAction(t("tray_pause"))
    _is_running = [True]  # mutable for closure

    def on_start():
        try:
            live_trans.start()
            overlay.set_running(True)
            _is_running[0] = True
            pause_action.setText(t("tray_pause"))
        except Exception as e:
            log.error(f"Start error: {e}", exc_info=True)

    def on_pause():
        live_trans.pause()
        overlay.set_running(False)
        _is_running[0] = False
        pause_action.setText(t("tray_resume"))

    def on_resume():
        live_trans.resume()
        overlay.set_running(True)
        _is_running[0] = True
        pause_action.setText(t("tray_pause"))

    def on_toggle_pause():
        if _is_running[0]:
            on_pause()
        else:
            on_resume()

    pause_action.triggered.connect(on_toggle_pause)
    menu.addAction(pause_action)
    menu.addSeparator()

    # --- Show/hide overlay ---
    overlay_toggle_action = QAction(t("tray_hide_overlay"))

    _hide_notified = [False]

    def on_toggle_overlay():
        if overlay.isVisible():
            overlay.hide()
            overlay_toggle_action.setText(t("tray_show_overlay"))
            if not _hide_notified[0]:
                _hide_notified[0] = True
                tray.showMessage(
                    "LiveTranslate",
                    t("hide_tray_hint"),
                    QSystemTrayIcon.MessageIcon.Information,
                    3000,
                )
        else:
            overlay.show()
            overlay.raise_()
            overlay_toggle_action.setText(t("tray_hide_overlay"))

    overlay_toggle_action.triggered.connect(on_toggle_overlay)
    menu.addAction(overlay_toggle_action)

    # --- Subtitle window toggle ---
    def _save_overlay_pos():
        settings = panel.get_settings()
        pos = overlay.pos()
        size = overlay.size()
        settings["overlay_x"] = pos.x()
        settings["overlay_y"] = pos.y()
        settings["overlay_w"] = size.width()
        settings["overlay_h"] = size.height()
        panel._current_settings.update({
            "overlay_x": pos.x(), "overlay_y": pos.y(),
            "overlay_w": size.width(), "overlay_h": size.height(),
        })
        _save_settings(settings)

    overlay.position_changed.connect(_save_overlay_pos)

    subwin_toggle_action = QAction(t("subwin_show"), checkable=True)

    def _save_subwin_state():
        settings = panel.get_settings()
        sm = settings.get("subtitle_mode") or {}
        sm["enabled"] = subwin.isVisible()
        pos = subwin.pos()
        sm["window_x"] = pos.x()
        sm["window_y"] = pos.y()
        settings["subtitle_mode"] = sm
        panel._current_settings["subtitle_mode"] = sm
        _save_settings(settings)

    _subwin_notified = [False]

    def on_toggle_subwin(checked):
        if checked:
            subwin.show()
            subwin.raise_()
            if not _subwin_notified[0]:
                _subwin_notified[0] = True
                tray.showMessage(
                    "LiveTranslate",
                    t("subwin_drag_hint"),
                    QSystemTrayIcon.MessageIcon.Information,
                    3000,
                )
        else:
            subwin.hide()
        overlay.set_subtitle_checked(checked)
        _save_subwin_state()

    subwin_toggle_action.toggled.connect(on_toggle_subwin)
    subwin.position_changed.connect(_save_subwin_state)

    # Sync when subtitle window is manually closed (e.g. Alt+F4)
    def _on_subwin_closed():
        subwin_toggle_action.blockSignals(True)
        subwin_toggle_action.setChecked(False)
        subwin_toggle_action.blockSignals(False)
        overlay.set_subtitle_checked(False)
        _save_subwin_state()

    subwin.window_closed.connect(_on_subwin_closed)

    # Restore subtitle window visibility from saved state
    if subwin_was_enabled:
        subwin_toggle_action.setChecked(True)

    menu.addAction(subwin_toggle_action)

    # Quick toggle for subtitle-window click-through (mirrors the settings checkbox).
    subwin_ct_action = QAction(t("subwin_click_through_tray"), checkable=True)
    _subwin_init = panel.get_settings().get("subtitle_mode") or {}
    subwin_ct_action.setChecked(bool(_subwin_init.get("click_through", False)))

    def on_toggle_subwin_ct(checked):
        subwin.set_click_through(checked)
        settings = panel.get_settings()
        sm = settings.get("subtitle_mode") or {}
        sm["click_through"] = checked
        settings["subtitle_mode"] = sm
        panel._current_settings["subtitle_mode"] = sm
        _save_settings(settings)
        panel.sync_external_subtitle_click_through(checked)

    subwin_ct_action.toggled.connect(on_toggle_subwin_ct)
    menu.addAction(subwin_ct_action)

    # Connect overlay subtitle button
    def _on_overlay_subtitle_toggle():
        subwin_toggle_action.setChecked(not subwin_toggle_action.isChecked())

    overlay.subtitle_toggled.connect(_on_overlay_subtitle_toggle)

    # Connect panel subtitle settings changes
    def _on_panel_subtitle_changed(s):
        subwin.apply_settings(s)
        subwin_ct_action.blockSignals(True)
        subwin_ct_action.setChecked(bool(s.get("click_through", False)))
        subwin_ct_action.blockSignals(False)

    panel.subtitle_settings_changed.connect(_on_panel_subtitle_changed)

    def _on_reset_positions():
        screen = QApplication.primaryScreen()
        geo = screen.availableGeometry()
        subwin.move(100, 100)
        _save_subwin_state()
        ow, oh = overlay.width(), overlay.height()
        overlay.move(geo.right() - ow - 50, geo.bottom() - oh - 100)
        _save_overlay_pos()

    panel.reset_positions.connect(_on_reset_positions)

    menu.addSeparator()

    # --- Show log / panel ---
    log_action = QAction(t("tray_show_log"))
    panel_action = QAction(t("tray_show_panel"))

    def on_toggle_log():
        if log_window.isVisible():
            log_window.hide()
        else:
            log_window.show()
            log_window.raise_()

    def on_toggle_panel():
        if panel.isVisible():
            panel.hide()
        else:
            panel.show()
            panel.raise_()

    log_action.triggered.connect(on_toggle_log)
    panel_action.triggered.connect(on_toggle_panel)
    menu.addAction(panel_action)
    menu.addAction(log_action)

    # UI language selection shares the control panel setting.
    ui_lang_menu = QMenu(t("tray_menu_ui_lang"))
    ui_lang_group = QActionGroup(ui_lang_menu)
    ui_lang_group.setExclusive(True)
    ui_lang_actions = {}
    for code, name in UI_LANGUAGES:
        action = QAction(name, ui_lang_group, checkable=True)
        ui_lang_actions[code] = action
        ui_lang_menu.addAction(action)
        action.triggered.connect(lambda checked=False, lang=code: _stage_ui_language(lang))

    def _sync_ui_language_menu(*_):
        action = ui_lang_actions.get(panel.get_settings().get("ui_lang", get_lang()))
        if action is not None:
            action.setChecked(True)

    def _stage_ui_language(lang):
        # This setting needs Confirm (and potentially a restart), even via tray.
        panel.show()
        panel.raise_()
        panel._ui_lang_combo.setCurrentIndex(panel._ui_lang_combo.findData(lang))
        _sync_ui_language_menu()

    panel.settings_changed.connect(_sync_ui_language_menu)
    ui_lang_menu.aboutToShow.connect(_sync_ui_language_menu)
    _sync_ui_language_menu()
    menu.addMenu(ui_lang_menu)
    menu.addSeparator()

    # --- Overlay submenu (click-through, topmost, auto-scroll, taskbar) ---
    overlay_menu = QMenu(t("tray_menu_overlay"))

    ct_action = QAction(t("click_through"), checkable=True)
    topmost_action = QAction(t("top_most"), checkable=True)
    topmost_action.setChecked(True)
    autoscroll_action = QAction(t("auto_scroll"), checkable=True)
    autoscroll_action.setChecked(True)
    taskbar_action = QAction(t("taskbar"), checkable=True)

    # Tray → overlay sync
    ct_action.toggled.connect(lambda v: overlay._handle._ct_check.setChecked(v))
    topmost_action.toggled.connect(
        lambda v: overlay._handle._topmost_check.setChecked(v)
    )
    autoscroll_action.toggled.connect(
        lambda v: overlay._handle._auto_scroll.setChecked(v)
    )
    taskbar_action.toggled.connect(
        lambda v: overlay._handle._taskbar_check.setChecked(v)
    )

    # Overlay → tray sync
    overlay._handle.click_through_toggled.connect(lambda v: ct_action.setChecked(v))
    overlay._handle.topmost_toggled.connect(lambda v: topmost_action.setChecked(v))
    overlay._handle.auto_scroll_toggled.connect(
        lambda v: autoscroll_action.setChecked(v)
    )
    overlay._handle.taskbar_toggled.connect(lambda v: taskbar_action.setChecked(v))

    overlay_menu.addAction(ct_action)
    overlay_menu.addAction(topmost_action)
    overlay_menu.addAction(autoscroll_action)
    overlay_menu.addAction(taskbar_action)
    menu.addMenu(overlay_menu)

    # --- Model submenu ---
    model_menu = QMenu(t("tray_menu_model"))
    model_action_group = QActionGroup(model_menu)
    model_action_group.setExclusive(True)

    def _rebuild_model_menu():
        for a in model_action_group.actions():
            model_action_group.removeAction(a)
        model_menu.clear()
        settings = panel.get_settings()
        models = settings.get("models", [])
        active = settings.get("active_model", 0)
        if settings.get("translation_backend") == LOCAL_BACKEND:
            models = [local_model_config(settings)]
            active = 0
        for i, m in enumerate(models):
            name = m.get("name", m.get("model", "?"))
            action = QAction(name, checkable=True)
            if i == active:
                action.setChecked(True)
            model_action_group.addAction(action)
            action.triggered.connect(lambda checked, idx=i: _on_tray_model_switch(idx))
            model_menu.addAction(action)

    def _on_tray_model_switch(index):
        if panel.get_settings().get("translation_backend") == LOCAL_BACKEND:
            return
        models = panel.get_settings().get("models", [])
        if 0 <= index < len(models):
            from control_panel import _save_settings

            settings = panel.get_settings()
            settings["active_model"] = index
            panel._current_settings["active_model"] = index
            _save_settings(settings)
            panel.sync_external_active_model(index)
            live_trans._on_model_changed(models[index])
            overlay.set_models(models, index)

    def on_overlay_model_switch(index):
        if panel.get_settings().get("translation_backend") == LOCAL_BACKEND:
            return
        models = panel.get_settings().get("models", [])
        if 0 <= index < len(models):
            from control_panel import _save_settings

            settings = panel.get_settings()
            settings["active_model"] = index
            panel._current_settings["active_model"] = index
            _save_settings(settings)
            panel.sync_external_active_model(index)
            live_trans._on_model_changed(models[index])
        _rebuild_model_menu()

    model_menu.aboutToShow.connect(_rebuild_model_menu)
    menu.addMenu(model_menu)

    # --- Target language submenu ---
    lang_menu = QMenu(t("tray_menu_target_lang"))
    lang_action_group = QActionGroup(lang_menu)
    lang_action_group.setExclusive(True)
    _lang_actions = {}

    def _rebuild_target_language_menu():
        for action in list(_lang_actions.values()):
            lang_action_group.removeAction(action)
        lang_menu.clear()
        _lang_actions.clear()
        model = panel.get_active_model()
        current = target_language_selection(
            panel.get_settings().get("target_language", DEFAULT_TARGET_LANGUAGE), model,
        )
        for code, name in target_languages_for_model(model):
            action = QAction(f"{code} - {name}", lang_menu, checkable=True)
            lang_action_group.addAction(action)
            action.triggered.connect(lambda checked, lc=code: _on_tray_lang_switch(lc))
            lang_menu.addAction(action)
            _lang_actions[code] = action
            action.setChecked(code == current)

    lang_menu.aboutToShow.connect(_rebuild_target_language_menu)

    def _on_tray_lang_switch(lang_code):
        overlay.set_target_language(lang_code)
        live_trans._on_target_language_changed(lang_code)
        from control_panel import _save_settings

        settings = panel.get_settings()
        settings["target_language"] = lang_code
        panel._current_settings["target_language"] = lang_code
        _save_settings(settings)

    # Overlay → tray lang sync
    def _on_overlay_lang_changed(lang_code):
        if lang_code in _lang_actions:
            _lang_actions[lang_code].setChecked(True)

    overlay.target_language_changed.connect(_on_overlay_lang_changed)

    menu.addMenu(lang_menu)

    # --- ASR language hint submenu ---
    asr_lang_menu = QMenu(t("tray_menu_asr_lang"))
    asr_lang_action_group = QActionGroup(asr_lang_menu)
    asr_lang_action_group.setExclusive(True)
    _asr_lang_actions = {}
    for code, name in SOURCE_LANGUAGES:
        label = t("asr_lang_auto") if code == "auto" else name
        action = QAction(f"{code} - {label}", checkable=True)
        asr_lang_action_group.addAction(action)
        action.triggered.connect(lambda checked, c=code: _on_tray_asr_lang(c))
        asr_lang_menu.addAction(action)
        _asr_lang_actions[code] = action

    def _sync_asr_language_controls(*_):
        code = panel.get_settings().get("asr_language", "auto")
        overlay.set_source_language(code)
        if code in _asr_lang_actions:
            _asr_lang_actions[code].setChecked(True)

    def _on_tray_asr_lang(code):
        settings = panel.get_settings()
        settings["asr_language"] = code
        panel._current_settings["asr_language"] = code
        _save_settings(settings)
        panel.sync_external_asr_language(code)
        _sync_asr_language_controls()

    menu.addMenu(asr_lang_menu)
    menu.addSeparator()

    # --- Export submenu ---
    export_menu = QMenu(t("export_menu"))
    export_orig_action = QAction(t("export_original"))
    export_trans_action = QAction(t("export_translation"))
    export_all_action = QAction(t("export_all"))
    export_orig_action.triggered.connect(lambda: overlay.export_messages("original", parent=panel))
    export_trans_action.triggered.connect(lambda: overlay.export_messages("translation", parent=panel))
    export_all_action.triggered.connect(lambda: overlay.export_messages("both", parent=panel))
    export_menu.addAction(export_orig_action)
    export_menu.addAction(export_trans_action)
    export_menu.addAction(export_all_action)
    menu.addMenu(export_menu)
    menu.addSeparator()

    # --- Quit ---
    quit_action = QAction(t("quit"))

    shutting_down = False

    def shutdown(exit_code):
        nonlocal shutting_down
        if shutting_down:
            return
        shutting_down = True
        try:
            live_trans.stop()
        finally:
            app.exit(exit_code)

    def on_quit():
        shutdown(0)

    def on_restart():
        if shutting_down:
            return
        managed = bool(os.environ.get(LAUNCHED_ENV))
        if not managed:
            try:
                restart_after_exit()
            except OSError as error:
                log.error("Could not start the restart launcher: %s", error)
                QMessageBox.warning(panel, panel.windowTitle(), t("settings_restart_failed"))
                return
        shutdown(RESTART_EXIT_CODE if managed else 0)

    panel.restart_requested.connect(on_restart)
    quit_action.triggered.connect(on_quit)
    menu.addAction(quit_action)

    # --- Connect overlay signals ---
    overlay.settings_requested.connect(on_toggle_panel)
    overlay.target_language_changed.connect(live_trans._on_target_language_changed)

    overlay.source_language_changed.connect(_on_tray_asr_lang)
    panel.settings_changed.connect(_sync_asr_language_controls)
    _sync_asr_language_controls()
    overlay.model_switch_requested.connect(on_overlay_model_switch)
    overlay.start_requested.connect(on_resume)
    overlay.stop_requested.connect(on_pause)
    overlay.hide_requested.connect(on_toggle_overlay)
    overlay.quit_requested.connect(on_quit)

    tray.setContextMenu(menu)
    tray.show()

    def _on_memory_warning(rss_mb: float):
        tray.showMessage(
            "LiveTranslate",
            t("mem_warning_msg").format(rss=int(rss_mb)),
            QSystemTrayIcon.MessageIcon.Warning,
            10000,
        )

    live_trans.set_memory_warning_callback(_on_memory_warning)

    QTimer.singleShot(500, on_start)
    signal.signal(signal.SIGINT, lambda *_: on_quit())
    timer = QTimer()
    timer.timeout.connect(lambda: None)
    timer.start(200)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
