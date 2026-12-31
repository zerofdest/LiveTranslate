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

from livetranslate.asr.local_settings import CRISPASR_SETTINGS
from livetranslate.assets import ASR_MODELS
from livetranslate.config.defaults import ASR_LANGUAGE_MODELS_KEY, HAAS_ASR_MODEL, HAAS_REMINDER_DISMISSED
from livetranslate.config.ipc import managed_request
from livetranslate.config.languages import SOURCE_LANGUAGES
from livetranslate.config.service import SettingsService
from livetranslate.i18n import set_lang, t
from livetranslate.launch_entry import RESTART_EXIT_CODE
from livetranslate.paths import MODEL_DIR, resolve_user_path
from livetranslate.startup import gui_step, mark
from livetranslate.subtitles.lines import extra_target_languages
from livetranslate.translation.local.config import LOCAL_BACKEND, translation_limit_ms
from livetranslate.translation.local.downloads import verify_model


log = logging.getLogger("LiveTranslate.Desktop")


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
        self.caption_targets: frozenset[str] | None = None
        self._meter_at = 0
        self._clear = False

    def configure(self, settings):
        subtitle = settings["subtitle_mode"]
        # None disables captions. An empty set still publishes primary/original lines.
        enabled = subtitle["enabled"] or subtitle["obs_enabled"]
        self.caption_targets = frozenset(extra_target_languages(subtitle["lines"])) if enabled else None

    def update_text(self, text, translations, *, msg_id, original_only=False):
        # Either renderer may have been disabled during translation.
        if self.caption_targets is None:
            return
        row = {"id": msg_id, "text": text, "translations": dict(translations)}
        if original_only:
            row["original_only"] = True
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
    def __init__(self, config, saved, preloaded, translation_readiness,
                 publish_startup_trace, emit):
        mark("GUI initialization started")
        if saved.get("ui_lang"):
            set_lang(saved["ui_lang"])
        self._config = config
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
        self._calibration = None
        self._calibration_failed = False
        self._ack_revision = 0
        self._running_revision = None
        self.glossary_error = None
        self._source_generation = 0
        self._display = _Display(emit)
        self.service = SettingsService(config, saved)
        self._display.configure(self.service.snapshot())
        self.service.synchronize = self._synchronize
        self.service.committed.connect(self._on_commit)
        gui_step("Effective settings initialized")

    def settings(self):
        with self._lock:
            return self.service.snapshot()

    def config_status(self):
        with self._lock:
            status = {"written": self.service.revision, "acknowledged": self._ack_revision,
                      "running": self._running_revision, "failed": self._startup_failed}
            if self._calibration is not None:
                status["calibrating"] = True
            if self._calibration_failed:
                status["calibrationFailed"] = True
            return status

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

            app = LiveTranslateApp(self._config, display=self._display, warning=self._warn,
                                   preloaded=self._preloaded, translation_readiness=self._readiness)
            self._pipeline = app
            self._preloaded = None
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
        self._schedule_calibration()

    def _needs_calibration(self, force=False):
        with self._lock:
            settings = self.service.select("translation_backend", LOCAL_BACKEND)
            return (not self._startup_failed and not self._stopped.is_set()
                    and not self._restart and not self._manual_restart and not self._update_pending
                    and self._pending is None and settings["translation_backend"] == LOCAL_BACKEND
                    and settings[LOCAL_BACKEND]["max_translate_time_enabled"]
                    and (force or translation_limit_ms(settings) is None))

    def _schedule_calibration(self, *, force=False):
        with self._lock:
            if (self._running_revision is None or self._calibration is not None
                    or not self._needs_calibration(force)):
                return False
            token = self._calibration = object()
            self._calibration_failed = False
            self._publish_status()
            threading.Thread(target=self._calibrate_translation, args=(token, force), daemon=True,
                             name="LiveTranslate-Calibration").start()
            return True

    def _calibrate_translation(self, token=None, force=False):
        def current():
            with self._lock:
                return self._calibration is token and self._needs_calibration(force)

        failed = False
        try:
            # The launcher reports full readiness only after all startup checks pass.
            # Bound polling if a diagnostic event was lost during startup.
            deadline = time.monotonic() + 300
            failures = 0
            while current():
                if time.monotonic() >= deadline:
                    raise TimeoutError("Pipeline readiness was not confirmed")
                try:
                    state = managed_request("startup_status")
                    failures = 0
                except OSError:
                    failures += 1
                    if failures >= 3:
                        raise
                    self._stopped.wait(.2)
                    continue
                if state["pipeline_failed"] or state["translation_failed"]:
                    raise RuntimeError("Local pipeline startup failed")
                if state["pipeline_ready"] and state["translation_ready"]:
                    break
                self._stopped.wait(.2)
            else:
                return

            from livetranslate.pipeline.controller import timed_translation
            from livetranslate.translation.calibration import SOURCE
            from livetranslate.translation.configuration import prepare_translator, close_translator
            from livetranslate.translation.local.config import local_model_config

            with self._lock:
                if not current():
                    return
                settings = self.service.snapshot()
            # Use the running gateway, with separate usage counters and no history writes.
            model = local_model_config(settings)
            client = prepare_translator(self._config, settings, model)
            try:
                if not current():
                    return
                result, elapsed = timed_translation(
                    client.translate, SOURCE, "en", remember=False, calibration=True)
                if not result or client.last_plamo_warnings:
                    raise ValueError("No complete calibration translation")
            finally:
                close_translator(client)

            ms = 50 * math.ceil(elapsed / 50)
            with self._lock:
                if not current() or local_model_config(self.service.snapshot()) != model:
                    return
                self._commit({LOCAL_BACKEND: {"max_translate_time_by_model": {model["model"]: ms}}},
                             origin="calibration")
            log.info("Translation calibration: %.3f ms, Max Translate Time: %d ms", elapsed, ms)
        except Exception as error:
            failed = True
            log.warning("Translation calibration skipped: %s", error)
        finally:
            with self._lock:
                if token is not None and self._calibration is token:
                    self._calibration = None
                    self._calibration_failed = failed
                    self._publish_status()

    @staticmethod
    def _calibration_target(settings):
        local = settings[LOCAL_BACKEND]
        return (settings["translation_backend"], local["model"], local["max_translate_time_enabled"],
                translation_limit_ms(settings))

    def _on_commit(self, previous, current, origin):
        if origin == "startup":
            return
        if any(previous.get(key) != current.get(key) for key in (
                CRISPASR_SETTINGS, "asr_language", ASR_LANGUAGE_MODELS_KEY)):
            self._source_generation += 1
        self._display.configure(current)
        self._emit("settings", current)
        if origin != "calibration" and self._calibration_target(previous) != self._calibration_target(current):
            # Invalidate an in-flight sample even on a rapid disable / re-enable.
            # Only hot edits need a new job here. A restart calibrates at startup.
            self._calibration = None
            self._calibration_failed = False
            self._schedule_calibration()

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
                    rss_mb = proc.memory_info().rss / (1024 * 1024)
                    self._emit("resources", {"cpu": int(proc.cpu_percent() / cores), "rss": rss_mb})
                    if tick % 30 == 0 and self._pipeline is not None:
                        self._pipeline.log_memory(rss_mb)
                except (OSError, psutil.Error) as exc:
                    log.debug("Process statistics unavailable: %s", exc)

    def _reply(self, **fields):
        return {"settings": self.service.snapshot(), "restart": self._restart,
                "configStatus": self.config_status(), **fields}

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
            if (self._stopped.is_set() or self._restart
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
        if method == "source":
            return self._source(params)
        with self._lock:
            if method == "restart":
                if params:
                    raise ValueError("Unexpected restart parameters")
                return self._request_restart()
            if self._stopped.is_set() or self._restart or self._manual_restart or self._update_pending:
                raise RuntimeError("Desktop runtime is closing")
            if method == "updateTranslateTime":
                if (params.get("model") != self.service.get(LOCAL_BACKEND)["model"]
                        or not self._schedule_calibration(force=True)):
                    raise ValueError(t("max_translate_time_unavailable"))
                return True
            if method == "cancelRuntimeUpdate":
                self._prepared_update = None
                return True
            if method == "patch":
                return self._commit(params["changes"])
            if method == "disableGlossary":
                return self._commit({LOCAL_BACKEND: {"glossary_path": ""}}, force_glossary=True)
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
                    return self._commit({**changes, HAAS_REMINDER_DISMISSED: True})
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
                if model == HAAS_ASR_MODEL and self.service.get(HAAS_REMINDER_DISMISSED) is True:
                    return self._reply()
                return self._reply(needsDownload=model, directory=str(directory))
            if not params.get("confirm"):
                return self._reply(needsConfirm=model)
            return self._commit({**changes, CRISPASR_SETTINGS: {"asr_model": model}})

    def close(self):
        with self._lock:
            if self._stopped.is_set():
                return RESTART_EXIT_CODE if self._restart else 0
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
        return RESTART_EXIT_CODE if self._restart else 0
