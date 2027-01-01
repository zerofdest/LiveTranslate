"""Single transaction boundary for committed settings and post-save notifications."""
from copy import deepcopy
from dataclasses import dataclass
import logging

from livetranslate.config import settings as store
from livetranslate.config.normalize import startup_values
from livetranslate.config.defaults import (
    API_MODEL_DEFAULTS, ASR_LANGUAGE_MODELS_KEY, OBS_MIN_PORT, OPENAI_PROFILE, STARTUP_CONFIG, USER_DEFAULTS,
)
from livetranslate.asr.local_settings import (
    CRISPASR_SETTINGS, asr_restart_key, normalize_asr_language_models,
)
from livetranslate.config.languages import target_language_selection
from livetranslate.i18n import UI_LANGUAGE_CODES
from livetranslate.translation.configuration import (
    close_translator, prepare_translator, validate_api, validate_local,
)
from livetranslate.translation.local.config import LOCAL_BACKEND, local_model_config, server_command, translation_limit_ms
from livetranslate.translation.prompts import translation_prompts
from livetranslate.paths import GLOSSARY_INDEX_FILE
from livetranslate.translation.glossary import publish_glossary

log = logging.getLogger("LiveTranslate.Settings")

_RUNTIME_KEYS = {
    "asr_language", CRISPASR_SETTINGS, "audio_device", "mic_device", "timeout",
    "target_language", "hide_same_language_subtitles",
}


def _apply_changes(result, changes, baseline=None):
    """Apply a patch or only the edited draft fields to a private working copy."""
    if baseline is not None:
        for key in baseline.keys() - changes.keys():
            result.pop(key, None)
    for key, value in changes.items():
        if baseline is not None and key in baseline and value == baseline[key]:
            continue
        if (isinstance(value, dict) and isinstance(result.get(key), dict)
                and (baseline is None or isinstance(baseline.get(key), dict))):
            _apply_changes(result[key], value, None if baseline is None else baseline[key])
        else:
            result[key] = deepcopy(value)


def active_model_for(settings):
    """Read a normalized service snapshot after checking backend and model index."""
    if settings["translation_backend"] == LOCAL_BACKEND:
        return local_model_config(settings)
    return settings["models"][settings["active_model"]]


@dataclass(frozen=True)
class CommitResult:
    success: bool
    restart_required: bool = False
    glossary_error: str | None = None
    error: str | None = None

    def __bool__(self):
        return self.success


def persist_settings(previous, proposed, path, *, glossary_path=None, force=False):
    """Save a change atomically. An unchanged glossary refresh returns None."""
    undo = None
    if glossary_path is not None:
        try:
            undo = publish_glossary(proposed[LOCAL_BACKEND], glossary_path)
        except (OSError, ValueError, TypeError, RuntimeError) as error:
            return CommitResult(False, glossary_error=str(error) or type(error).__name__)
        if not force and proposed == previous:
            return None
    try:
        store._save_settings(proposed, path)
    except (OSError, ValueError, TypeError, OverflowError, RecursionError) as error:
        log.warning("Settings transaction failed: %s", error)
        if undo is not None:
            try:
                undo()
            except OSError:
                log.exception("Unable to restore glossary after failed settings save")
        return CommitResult(False, error=str(error) if isinstance(error, store.SettingsReadError) else None)
    return CommitResult(True)


class _Event:
    """Direct callbacks. The desktop host serializes writes."""

    def __init__(self):
        self._listeners = []

    def connect(self, callback):
        self._listeners.append(callback)

    def emit(self, *args):
        for callback in tuple(self._listeners):
            callback(*args)


class SettingsService:
    """Own the effective committed snapshot. Serialize commits on one thread.
    Readers receive independent copies.
    """

    def __init__(self, config=STARTUP_CONFIG, saved_settings=None, *, path=None, glossary_path=None):
        self.committed = _Event()
        self.settings_changed = _Event()
        self._config = config
        self._path = path
        self._glossary_path = glossary_path or GLOSSARY_INDEX_FILE
        self._persisted = (deepcopy(saved_settings) if saved_settings is not None
                           else store._load_saved_settings(path) or {})
        self._settings = startup_values(self._persisted)
        self._asr_fields = frozenset(self._settings[CRISPASR_SETTINGS])
        self._revision = 0
        self._publishing = False
        self._initial_published = False
        self._factory = self._install = None
        self._active = self._settings
        self._staged = None
        self.synchronize = None
        self._normalize(self._settings, startup=True)
        self._startup_key = self._restart_key(self._settings)

    @property
    def revision(self):
        return self._revision

    def snapshot(self):
        """Mutable full copy for draft/edit transactions only."""
        return deepcopy(self._settings)

    def get(self, key, default=None):
        """Read only the requested field, protecting nested mutable values."""
        return deepcopy(self._settings.get(key, default))

    def select(self, *keys):
        return {key: self.get(key) for key in keys if key in self._settings}

    def persisted_snapshot(self):
        return deepcopy(self._persisted)

    def _normalize(self, proposed, *, startup=False):
        proposed[ASR_LANGUAGE_MODELS_KEY] = normalize_asr_language_models(proposed.get(ASR_LANGUAGE_MODELS_KEY))

        # Repair missing startup selections. Reject invalid live edits before saving.
        models = proposed.get("models")
        if not isinstance(models, list) or not models or not all(isinstance(m, dict) for m in models):
            if not startup:
                raise ValueError("Settings require at least one translation model")
            tc = self._config["translation"]
            models = proposed["models"] = [{
                "name": tc["model"], "api_base": tc["api_base"], "api_key": tc["api_key"],
                "model": tc["model"], "context_turns": tc.get("context_turns", API_MODEL_DEFAULTS["context_turns"]),
            }]
        index = proposed.get("active_model")
        if type(index) is not int or not 0 <= index < len(models):
            if not startup:
                raise ValueError("Invalid active model index")
            proposed["active_model"] = USER_DEFAULTS["active_model"]
        if proposed.get("translation_backend") not in (LOCAL_BACKEND, OPENAI_PROFILE):
            if not startup:
                raise ValueError("Invalid translation backend")
            proposed["translation_backend"] = USER_DEFAULTS["translation_backend"]
        if not startup and proposed.get("ui_lang") not in UI_LANGUAGE_CODES:
            raise ValueError("Invalid UI language")
        model = active_model_for(proposed)
        proposed["target_language"] = target_language_selection(proposed.get("target_language"), model)
        proposed.setdefault("timeout", USER_DEFAULTS["timeout"])
        proposed.setdefault("asr_language", self._config["asr"]["language"])
        proposed["translation_prompts"] = translation_prompts(proposed)
        proposed.setdefault("hide_same_language_subtitles", USER_DEFAULTS["hide_same_language_subtitles"])
        return model

    def _validate(self, proposed, previous, changes):
        """Validate the draft and return the API profiles checked in this transaction."""
        submitted = proposed["models"] if "models" in changes or proposed["models"] != previous["models"] else ()
        for model in submitted:
            validate_api(model)
        if LOCAL_BACKEND in changes or proposed.get(LOCAL_BACKEND) != previous.get(LOCAL_BACKEND):
            validate_local(proposed[LOCAL_BACKEND])
        if type(proposed["timeout"]) is not int or not 1 <= proposed["timeout"] <= 60:
            raise ValueError("Invalid timeout")
        asr = proposed[CRISPASR_SETTINGS]
        if asr != previous[CRISPASR_SETTINGS]:
            # Startup already supplies every editable ASR field.
            if not isinstance(asr, dict) or asr.keys() - self._asr_fields:
                raise ValueError("Unexpected ASR settings")
            from livetranslate.asr.crispasr import ASRSettings
            ASRSettings.from_settings(asr, proposed["asr_language"])
        if type(proposed["hide_same_language_subtitles"]) is not bool:
            raise ValueError("Invalid hide_same_language_subtitles")
        for key in ("overlay_w", "overlay_h", "panel_h"):
            if key in proposed and (type(proposed[key]) is not int or proposed[key] <= 0):
                raise ValueError(f"Invalid {key}")
        subtitle = proposed.get("subtitle_mode") or {}
        for key in ("enabled", "click_through", "obs_enabled"):
            if key in subtitle and type(subtitle[key]) is not bool:
                raise ValueError(f"Invalid subtitle {key}")
        if "obs_port" in subtitle:
            port = subtitle["obs_port"]
            if type(port) is not int or not OBS_MIN_PORT <= port <= 65535:
                raise ValueError("Invalid OBS Browser Source port")
        for key in ("window_x", "window_y"):
            if subtitle.get(key) is not None and type(subtitle[key]) is not int:
                raise ValueError(f"Invalid subtitle {key}")
        for key in ("overlay_x", "overlay_y", "panel_x", "panel_y"):
            if proposed.get(key) is not None and type(proposed[key]) is not int:
                raise ValueError(f"Invalid {key}")
        return submitted

    def _restart_key(self, settings):
        return (server_command(settings), asr_restart_key(settings), settings["ui_lang"])

    def bind_translator(self, factory, install):
        self._factory, self._install = factory, install

    def _prepare(self, proposed, model, submitted, *, restart, force_write):
        # Exercise edited inactive transports as well. No network requests.
        for item in submitted:
            if item != model and item not in self._settings["models"]:
                close_translator(prepare_translator(self._config, proposed, item, self._factory))
        # Local engine changes restart the process. The supervisor applies
        # prompt and context edits directly to the running gateway.
        if proposed["translation_backend"] == LOCAL_BACKEND:
            return None
        changed = (model != active_model_for(self._active)
                   or self._active["translation_prompts"][OPENAI_PROFILE]
                   != proposed["translation_prompts"][OPENAI_PROFILE])
        if not (changed or restart or force_write):
            return None
        if not submitted:
            # A switch can select a saved API that has not been checked yet.
            validate_api(model)
        candidate = prepare_translator(self._config, proposed, model, self._factory)
        if changed and not restart:
            return candidate
        close_translator(candidate)
        return None

    def publish_initial(self):
        """Construct once, after the UI and pipeline have been connected."""
        if not self._initial_published:
            model = active_model_for(self._settings)
            if self._settings["translation_backend"] == OPENAI_PROFILE:
                validate_api(model)
            candidate = prepare_translator(self._config, self._settings, model, self._factory)
            self._publish({}, self._settings, "startup", False, candidate, initial=True)
            self._initial_published = True

    def discard_pending(self):
        if self._staged is not None:
            close_translator(self._staged[2])
            self._staged = None

    def activate_pending(self):
        """Publish an acknowledged snapshot against the previous live revision."""
        if self._staged is not None:
            origin, restart, candidate = self._staged
            self._staged = None
            self._publish(self._active, self._settings, origin, restart, candidate)

    def commit_changes(self, changes, *, baseline=None, origin="external", force_glossary=False,
                       reset_positions=False, force_write=False, force_restart=False):
        """Merge a nested patch or a draft diff, validate, save once, then publish.

        Draft deletions use the baseline. A requested position reset belongs
        to the same transaction, even if a window moved with the editor open.
        """
        if self._publishing:
            log.warning("Ignoring reentrant settings submission during notification")
            return CommitResult(False)
        previous = self._settings
        try:
            proposed = deepcopy(previous)
            _apply_changes(proposed, changes, baseline)
            if baseline is not None and changes.get("models") != baseline.get("models"):
                proposed["active_model"] = changes.get("active_model", USER_DEFAULTS["active_model"])
            if reset_positions:
                proposed.update(overlay_x=None, overlay_y=None)
                proposed["subtitle_mode"].update(window_x=None, window_y=None)
            if (baseline is None and "active_model" in changes
                    and proposed.get("translation_backend") == LOCAL_BACKEND):
                raise ValueError("Cannot select an API model while the local backend is active")
            model = self._normalize(proposed)
            submitted = self._validate(proposed, previous, changes)
            local = proposed[LOCAL_BACKEND]
            previous_local = previous[LOCAL_BACKEND]
            # The editor applies this on toggle so subsequent draft edits win.
            # A direct patch has no editor and must apply the transition here.
            if (baseline is None and not previous_local["max_translate_time_enabled"]
                    and local["max_translate_time_enabled"] and local["parallel"] == 1):
                if local["ctx_size"] > (2**31 - 1) // 2:
                    raise ValueError("Invalid ctx_size")
                local["parallel"] = 2
                local["ctx_size"] *= 2
            restart = force_restart or self._restart_key(proposed) != self._startup_key
            source = local.get("glossary_path", "")
            refresh_glossary = (source != previous_local.get("glossary_path", "")
                                or (force_glossary and (source or previous_local.get("glossary_enabled"))))
            if proposed == previous and not force_write and not refresh_glossary:
                return CommitResult(True, restart)
            candidate = self._prepare(proposed, model, submitted, restart=restart, force_write=force_write)
        except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError) as error:
            log.warning("Invalid settings transaction: %s", error)
            return CommitResult(False, error=str(error) if isinstance(error, ValueError) else None)

        result = persist_settings(previous, proposed, self._path, force=force_write,
                                  glossary_path=self._glossary_path if refresh_glossary else None)
        if not result:
            close_translator(candidate)
            return CommitResult(True, restart) if result is None else result

        self.discard_pending()
        self._settings = self._persisted = proposed
        self._revision += 1
        self._staged = (origin, restart, candidate)
        if self.synchronize is None or self.synchronize(self.persisted_snapshot(), restart, self._revision):
            self.activate_pending()
        return CommitResult(True, restart)

    def _publish(self, previous, current, origin, restart, candidate, *, initial=False):
        self._publishing = True
        try:
            if candidate is not None and self._install is not None:
                self._install(candidate, current["target_language"])
                candidate = None  # ownership transferred to the pipeline
            if not initial and current != previous:
                self.committed.emit(deepcopy(previous), deepcopy(current), origin)
            if restart:
                return
            self._active = current
            # A timing update must not replace the translator or drop deferred ASR history.
            limit = translation_limit_ms(current)
            if (initial or limit != translation_limit_ms(previous)
                    or any(previous.get(key) != current.get(key) for key in _RUNTIME_KEYS)):
                runtime = {key: deepcopy(current[key]) for key in _RUNTIME_KEYS if key in current}
                runtime["max_translate_time_ms"] = limit
                self.settings_changed.emit(runtime)
        finally:
            close_translator(candidate)
            self._publishing = False
