"""Desktop adapter for the existing capture, ASR and translation pipeline.

Only small structured events leave this process. The host's emit callback must
enqueue and return without waiting for a webview or writing a socket.
"""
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
from livetranslate.translation.local.config import LOCAL_BACKEND
from livetranslate.translation.local.downloads import verify_model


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
    """Pipeline output port shared by the desktop and OBS renderers."""
    def __init__(self, emit):
        self._emit = emit
        self._subtitle = False, frozenset()
        self._meter_at = 0
        self._clear = False

    def configure(self, settings):
        subtitle = settings["subtitle_mode"]
        languages = extra_target_languages(subtitle["lines"])
        # One immutable reference for reads from the translation worker.
        self._subtitle = subtitle["enabled"] or subtitle.get("obs_enabled", False), frozenset(languages)

    def isVisible(self):
        return self._subtitle[0]

    def get_target_languages(self):
        return self._subtitle[1]

    def update_text(self, text, translations, *, msg_id=None, original_only=False):
        # Publish a complete, immutable-by-convention row after all translations.
        row = {"text": text, "translations": dict(translations)}
        if original_only:
            row["original_only"] = True
        if msg_id is not None:
            row["id"] = msg_id
        self._emit("subtitle", row)

    def audio_device_error(self, device, name, detail):
        label = t("label_mic" if device == "mic_device" else "label_audio")
        text = t("audio_device_error").format(label=label, name=name, detail=detail)
        self._emit("deviceError", {"device": device, "text": text})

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
        self._manual_restart = False
        self._update_pending = False
        self._prepared_update = None
        self._update_to_commit = None
        self._startup_failed = False
        self._ack_revision = 0 if managed else None
        self._running_revision = None
        self.glossary_error = None
        self._source_generation = 0
        self._display = _Display(emit)
        self.service = SettingsService(config, saved)
        self.service.initialize_effective()
        self._display.configure(self.service.snapshot())
        if managed:
            self.service.synchronize = self._synchronize
        self.service.committed.connect(self._on_commit)
        gui_step("Effective settings initialized")

    def settings(self):
        with self._lock:
            return self.service.snapshot()

    def config_status(self):
        with self._lock:
            return {"written": self.service.revision, "acknowledged": self._ack_revision,
                    "running": self._running_revision, "failed": self._startup_failed}

    def _publish_status(self):
        self._emit("configStatus", self.config_status())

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
            self._running_revision = self.service.revision
            gui_step("Pipeline start returned")
        except Exception as error:
            # Leave Settings accessible for correcting a device/model problem.
            mark(f"FAILED: GUI pipeline: {str(error)[:250]}")
            log.exception("Could not start pipeline")
            self._startup_failed = True
            self._warn(f"{t('config_failed')} {error}")
        finally:
            self._publish_trace()
        self._publish_status()
        if self.glossary_error:
            self._emit("glossaryError", {"error": self.glossary_error})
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
        if self._update_to_commit is not None:
            self._pending["update"] = self._update_to_commit
        acknowledged = self._flush()
        if not acknowledged and not was_pending:
            self._warn(t("settings_sync_pending"))
        return acknowledged

    def _flush(self):
        payload = self._pending
        if payload is None:
            return True
        try:
            reply = managed_request("commit", **payload)
            if type(reply.get("revision")) is not int or reply["revision"] != payload["revision"]:
                raise OSError("Settings revision was not acknowledged")
        except (OSError, TypeError, ValueError) as exc:
            log.warning("Settings synchronization pending: %s", exc)
            return False
        self._ack_revision = payload["revision"]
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
                if pending and self._flush():
                    self.service.activate_pending()
                    self._restart = pending["restart"] or self._manual_restart
                    if not self._restart and self._running_revision is not None:
                        self._running_revision = self.service.revision
                    self._publish_status()
                    if self._restart:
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
                "warning": None, "configStatus": self.config_status(), **fields}

    def _commit(self, changes, **options):
        if not isinstance(changes, dict):
            raise ValueError("Settings must be an object")
        # A failed initial start has no healthy worker to hot-swap into.
        # Only explicit panel confirmation requests a controlled restart.
        if self._startup_failed and options.get("origin") == "panel":
            options.update(force_restart=True, force_write=True)
        elif self._startup_failed and self._pending and self._pending["restart"]:
            options["force_restart"] = True
        result = self.service.commit_changes(changes, **options)
        if result.glossary_error:
            return self._reply(glossaryError=result.glossary_error)
        if not result:
            raise ValueError(result.error or t("settings_save_failed"))
        self._restart = result.restart_required and self._pending is None
        if not result.restart_required and self._pending is None and self._running_revision is not None:
            self._running_revision = self.service.revision
        if self._maintenance is not None:
            self._publish_status()
        return self._reply()

    def prepare_runtime_update(self, plan):
        """Remember verified bytes without stopping anything or saving a draft."""
        with self._lock:
            if (not self._managed or self._stopped.is_set() or self._restart
                    or self._manual_restart or self._update_pending):
                raise RuntimeError("The launcher is unavailable for a runtime update")
            self._prepared_update = plan
            return {"prepared": True}

    def _request_restart(self):
        """Restart the committed configuration, without another settings write."""
        if self._stopped.is_set() or self._update_pending:
            raise RuntimeError("Desktop runtime is closing")
        if self._manual_restart:
            return {"restart": self._restart}
        self._manual_restart = True
        # Already persisted changes may still be awaiting the supervisor.
        # Keep the same immutable revision and let the maintenance loop retry.
        if self._pending is None:
            self._restart = True
            self._emit("restart", {})
        else:
            self._warn(t("settings_sync_pending"))
        return {"restart": self._restart}

    def handle(self, method, params):
        if method == "devices":
            return devices()
        if method == "source":
            return self._source(params)
        with self._lock:
            if method == "restart":
                if params:
                    raise ValueError("Unexpected restart parameters")
                return self._request_restart()
            if self._stopped.is_set() or self._restart or self._manual_restart or self._update_pending:
                raise RuntimeError("Desktop runtime is closing")
            if method == "cancelRuntimeUpdate":
                self._prepared_update = None
                return True
            if method == "patch":
                return self._commit(params["changes"])
            if method == "disableGlossary":
                return self._commit({LOCAL_BACKEND: {"glossary_path": ""}}, prepare_glossary=True)
            if method in {"commit", "confirmRuntimeUpdate"}:
                baseline = params["baseline"]
                if not isinstance(baseline, dict):
                    raise ValueError("Missing settings baseline")
                extra = None
                if params.get("resetPositions"):
                    extra = {"overlay_x": None, "overlay_y": None,
                             "subtitle_mode": {"window_x": None, "window_y": None}}
                before = self.service.select("audio_device", "mic_device")
                update = method == "confirmRuntimeUpdate"
                if update and self._prepared_update is None:
                    raise ValueError("No verified runtime update")
                self._update_to_commit = self._prepared_update if update else None
                try:
                    result = self._commit(params["settings"], baseline=baseline, origin="panel",
                                          force_glossary=True, extra_changes=extra,
                                          force_restart=update, force_write=update)
                finally:
                    self._update_to_commit = None
                if update and not result.get("glossaryError"):
                    self._prepared_update = None
                    self._update_pending = True
                    return result
                # Confirming the same selection after reconnecting is an explicit retry.
                if (self._pipeline is not None and not result["restart"] and self._pending is None
                        and not result.get("glossaryError") and not self._startup_failed
                        and before == self.service.select("audio_device", "mic_device")):
                    self._pipeline.retry_failed_devices()
                return result
            raise ValueError("Unsupported desktop action")

    def _source(self, params):
        """Keep Japanese usable on Cohere during the optional Haas download."""
        language = params["language"]
        if language not in dict(SOURCE_LANGUAGES):
            raise ValueError("Unsupported source language")
        with self._lock:
            if self._stopped.is_set() or self._restart or self._manual_restart or self._update_pending:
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
        available = verify_model(
            asset, path, lambda: generation != self._source_generation or self._stopped.is_set()
        )
        with self._lock:
            if (generation != self._source_generation or self._stopped.is_set()
                    or self._restart or self._manual_restart or self._update_pending):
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
                self._restart = self._flush() and (pending["restart"] or self._manual_restart)
            self.service.discard_pending()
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
