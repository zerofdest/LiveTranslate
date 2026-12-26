"""Desktop adapter for the existing capture, ASR and translation pipeline.

Only small structured events leave this process. The host's emit callback must
enqueue and return without waiting for a webview or writing a socket.
"""
import hashlib
import logging
import math
import os
import threading
import time

import psutil

from livetranslate.asr.local_settings import ASR_MODELS, CRISPASR_SETTINGS
from livetranslate.config.defaults import ASR_LANGUAGE_MODELS_KEY, HAAS_ASR_MODEL
from livetranslate.config.ipc import managed_request
from livetranslate.config.languages import SOURCE_LANGUAGES
from livetranslate.config.service import SettingsService
from livetranslate.i18n import set_lang, t
from livetranslate.launch_entry import RESTART_EXIT_CODE, restart_after_exit
from livetranslate.paths import MODEL_DIR, resolve_user_path
from livetranslate.startup import gui_step, mark
from livetranslate.subtitles.lines import extra_target_languages


log = logging.getLogger("LiveTranslate.Desktop")
_DISMISSED = "haas_download_reminder_dismissed"


def devices():
    """Enumerate on demand. A missing microphone needn't block output selection."""
    result = {"outputs": [], "inputs": []}
    try:
        from livetranslate.audio.capture import list_input_devices, list_output_devices
    except (ImportError, OSError) as exc:
        log.warning("Audio device discovery unavailable: %s", exc)
        return result
    for key, discover in (("outputs", list_output_devices), ("inputs", list_input_devices)):
        try:
            result[key] = discover()
        except Exception as exc:
            log.warning("Could not enumerate audio %s: %s", key, exc)
    return result


class _Logs(logging.Handler):
    def __init__(self, emit):
        super().__init__(logging.DEBUG)
        self._send = emit
        self.setFormatter(logging.Formatter("%(name)s: %(message)s"))

    def emit(self, record):
        try:
            self._send("log", {
                "time": time.strftime("%H:%M:%S", time.localtime(record.created)),
                "level": record.levelname,
                "text": self.format(record)[:16384],
            })
        except Exception:
            self.handleError(record)


def _finite(value):
    value = float(value)
    return value if math.isfinite(value) else 0.0


class _Display:
    """Pipeline output port shared by the overlay and the subtitle window."""
    def __init__(self, emit):
        self._emit = emit
        self._subtitle = False, frozenset()
        self._meter_at = 0
        self._clear = False

    def configure(self, settings):
        subtitle = settings["subtitle_mode"]
        languages = extra_target_languages(subtitle["lines"])
        # One immutable reference for reads from the translation worker.
        self._subtitle = subtitle["enabled"], frozenset(languages)

    def isVisible(self):
        return self._subtitle[0]

    def get_target_languages(self):
        return self._subtitle[1]

    def update_text(self, text, translations):
        self._emit("subtitle", {"text": text, "translations": translations})

    def add_message(self, msg_id, timestamp, text, language, asr_ms):
        self._emit("message", {"id": msg_id, "time": timestamp, "text": text,
                               "language": language, "asrMs": _finite(asr_ms)})

    def update_translation(self, msg_id, text, ms):
        self._emit("translation", {"id": msg_id, "text": text, "ms": _finite(ms)})

    def update_translation_diagnostics(self, msg_id, text):
        self._emit("diagnostics", {"id": msg_id, "text": text})

    def update_asr_device(self, text):
        self._emit("status", {"text": text})

    def update_stats(self, asr, translated, prompt, completion, cost):
        self._emit("stats", {"asr": asr, "translated": translated, "prompt": prompt,
                            "completion": completion, "cost": _finite(cost)})

    def update_monitor(self, rms, vad_reading, mic_rms=None):
        # Decimate only the visual meters. Every PCM frame still reaches ASR.
        now = time.monotonic()
        clear = not rms and vad_reading is None and mic_rms is None
        if clear and self._clear:
            return
        if not clear and now < self._meter_at:
            return
        self._clear = clear
        self._meter_at = now + 0.08
        vad = None if vad_reading is None else {
            "probability": _finite(vad_reading.probability),
            "threshold": _finite(vad_reading.threshold),
            "neg_threshold": _finite(vad_reading.neg_threshold),
            "status": vad_reading.status,
        }
        self._emit("monitor", {"rms": _finite(rms),
                               "mic": None if mic_rms is None else _finite(mic_rms),
                               "vad": vad})


class Runtime:
    def __init__(self, config, saved, managed, preloaded, translation_readiness,
                 publish_startup_trace, emit):
        mark("GUI initialization started")
        if saved.get("ui_lang"):
            set_lang(saved["ui_lang"])
        self._config = config
        self._managed = managed
        self._preloaded = preloaded
        self._readiness = translation_readiness
        self._publish_trace = publish_startup_trace
        self._emit = emit
        self._logs = _Logs(emit)
        self._lock = threading.RLock()
        self._stopped = threading.Event()
        self._maintenance = None
        self._pipeline = None
        self._pending = None
        self._restart = False
        self._source_generation = 0
        self._display = _Display(emit)
        self.service = SettingsService(config, saved)
        self.service.initialize_effective()
        self._display.configure(self.service.snapshot())
        if managed:
            self.service.persisted_changed.connect(self._synchronize)
        self.service.committed.connect(self._on_commit)
        gui_step("Effective settings initialized")

    def settings(self):
        with self._lock:
            return self.service.snapshot()

    def _warn(self, text):
        self._emit("warning", {"text": text})

    def start(self):
        if self._maintenance is not None or self._stopped.is_set():
            raise RuntimeError("Desktop runtime can only start once")
        logging.getLogger().addHandler(self._logs)
        mark("GUI ready")
        gui_step("Startup callback entered")
        try:
            # Keep discovery/first run usable without loading audio or NumPy.
            from livetranslate.pipeline.controller import LiveTranslateApp

            app = LiveTranslateApp(self._config, warning=self._warn)
            self._pipeline = app
            app.adopt_preloaded(self._preloaded)
            self._preloaded = None
            app.translation_readiness = self._readiness
            app.set_overlay(self._display)
            app.set_subtitle_window(self._display)
            app.set_memory_warning_callback(
                lambda rss: self._warn(t("mem_warning_msg").format(rss=int(rss))))
            app.bind_settings(self.service)
            self.service.publish_initial()
            gui_step("Initial settings published")
            app.start()
            gui_step("Pipeline start returned")
        except Exception as error:
            # Leave Settings accessible for correcting a device/model problem.
            mark(f"FAILED: GUI pipeline: {str(error)[:250]}")
            log.exception("Could not start pipeline")
            self._warn(str(error))
        finally:
            self._publish_trace()
        self._maintenance = threading.Thread(target=self._maintain, daemon=True,
                                             name="LiveTranslate-Desktop")
        self._maintenance.start()

    def _on_commit(self, previous, current, origin):
        if origin == "startup":
            return
        if any(previous.get(key) != current.get(key) for key in (
                CRISPASR_SETTINGS, "asr_language", ASR_LANGUAGE_MODELS_KEY)):
            self._source_generation += 1
        self._display.configure(current)
        self._emit("settings", current)

    def _synchronize(self, saved, restart, revision):
        was_pending = self._pending is not None
        self._pending = {"saved": saved, "restart": restart, "revision": revision}
        if not self._flush() and not was_pending:
            self._warn(t("settings_sync_pending"))

    def _flush(self):
        payload = self._pending
        if payload is None:
            return True
        try:
            reply = managed_request("commit", **payload)
            if reply.get("revision") != payload["revision"]:
                raise OSError("Settings revision was not acknowledged")
        except (OSError, TypeError, ValueError) as exc:
            log.warning("Settings synchronization pending: %s", exc)
            return False
        self._pending = None
        return True

    def _maintain(self):
        proc = psutil.Process()
        proc.cpu_percent()
        cores = os.cpu_count() or 1
        tick = 0
        while not self._stopped.wait(1):
            tick += 1
            with self._lock:
                if self._stopped.is_set():
                    break
                pending = self._pending
                if pending and self._flush() and pending["restart"]:
                    self._restart = True
                    self._emit("restart", {})
            if tick % 2 == 0:
                try:
                    self._emit("resources", {"cpu": int(proc.cpu_percent() / cores),
                                             "rss": proc.memory_info().rss / (1024 * 1024)})
                    if tick % 30 == 0 and self._pipeline is not None:
                        self._pipeline._log_mem_periodic()
                except (OSError, psutil.Error) as exc:
                    log.debug("Process statistics unavailable: %s", exc)

    def _reply(self, **fields):
        return {"settings": self.service.snapshot(), "restart": self._restart,
                "warning": None, **fields}

    def _commit(self, changes, **options):
        if not isinstance(changes, dict):
            raise ValueError("Settings must be an object")
        result = self.service.commit_changes(changes, **options)
        if not result:
            raise ValueError(t("settings_save_failed"))
        self._restart = result.restart_required and self._pending is None
        return self._reply(warning=result.glossary_error)

    def handle(self, method, params):
        if method == "devices":
            return devices()
        if method == "source":
            return self._source(params)
        with self._lock:
            if self._stopped.is_set() or self._restart:
                raise RuntimeError("Desktop runtime is closing")
            if method == "patch":
                return self._commit(params["changes"])
            if method == "commit":
                baseline = params["baseline"]
                if not isinstance(baseline, dict):
                    raise ValueError("Missing settings baseline")
                extra = None
                if params.get("resetPositions"):
                    extra = {"overlay_x": None, "overlay_y": None,
                             "subtitle_mode": {"window_x": None, "window_y": None}}
                return self._commit(params["settings"], baseline=baseline, origin="panel",
                                    force_glossary=True, extra_changes=extra)
            raise ValueError("Unsupported desktop action")

    def _source(self, params):
        """Keep Japanese usable on Cohere during the optional Haas download."""
        language = params["language"]
        if language not in dict(SOURCE_LANGUAGES):
            raise ValueError("Unsupported source language")
        with self._lock:
            if self._stopped.is_set() or self._restart:
                raise RuntimeError("Desktop runtime is closing")
            local = self.service.get(CRISPASR_SETTINGS)
            preferences = self.service.get(ASR_LANGUAGE_MODELS_KEY)
            model = preferences["ja" if language == "ja" else "other"]
            changes = {"asr_language": language}
            self._source_generation += 1
            if model == local["asr_model"]:
                return self._commit(changes)
            if model == HAAS_ASR_MODEL:
                if params.get("dismiss"):
                    return self._commit({**changes, _DISMISSED: True})
                self._commit(changes)
            directory = resolve_user_path(local.get("model_path") or MODEL_DIR)
            asset = ASR_MODELS[model]
            path = directory / asset.filename
            generation = self._source_generation

        # Do not hold the settings lock during multi-hundred-megabyte reads.
        available = path.is_file()
        if available and asset.sha256:
            try:
                with path.open("rb") as stream:
                    digest = hashlib.sha256()
                    while chunk := stream.read(1024 * 1024):
                        if generation != self._source_generation or self._stopped.is_set():
                            break
                        digest.update(chunk)
                    available = digest.hexdigest() == asset.sha256
            except OSError:
                available = False
        with self._lock:
            if generation != self._source_generation or self._stopped.is_set() or self._restart:
                return self._reply()
            if not available:
                if model == HAAS_ASR_MODEL and self.service.get(_DISMISSED) is True:
                    return self._reply()
                return self._reply(needsDownload=model, directory=str(directory))
            if not params.get("confirm"):
                return self._reply(needsConfirm=model)
            return self._commit({**changes, CRISPASR_SETTINGS: {"asr_model": model}})

    def close(self):
        with self._lock:
            if self._stopped.is_set():
                return RESTART_EXIT_CODE if self._restart and self._managed else 0
            self._stopped.set()
            if self._pending is not None:
                pending = self._pending
                self._restart = self._flush() and pending["restart"]
        if self._maintenance is not None:
            self._maintenance.join()
        logging.getLogger().removeHandler(self._logs)
        self._logs.close()
        if self._pipeline is not None:
            self._pipeline.stop()
        if self._restart:
            if self._managed:
                return RESTART_EXIT_CODE
            restart_after_exit()
        return 0
