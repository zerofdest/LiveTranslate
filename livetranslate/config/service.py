"""Single transaction boundary for committed settings and post-save notifications."""
from copy import deepcopy
from dataclasses import dataclass
import logging

from livetranslate.config import settings as store
from livetranslate.config.defaults import API_MODEL_DEFAULTS, ASR_LANGUAGE_MODELS_KEY, OBS_MIN_PORT, USER_DEFAULTS
from livetranslate.asr.local_settings import (
    ASR_DEFAULT, CRISPASR_SETTINGS, asr_restart_key, normalize_asr_language_models,
)
from livetranslate.i18n import get_lang, source_language_selection, target_language_selection, UI_LANGUAGES
from livetranslate.translation.configuration import (
    close_translator, prepare_translator, validate_api, validate_local,
)
from livetranslate.translation.local.config import LOCAL_BACKEND, local_model_config, server_command
from livetranslate.translation.prompts import OPENAI_PROFILE, translation_prompts
from livetranslate.translation.glossary import (
    GLOSSARY_INDEX_FILE, glossary_needs_update,
    backup_glossary_files, prepare_glossary_settings, restore_glossary_files,
)

log = logging.getLogger("LiveTranslate.Settings")

_RUNTIME_KEYS = {
    "asr_language", CRISPASR_SETTINGS, "audio_device", "mic_device", "timeout",
    "target_language", "hide_same_language_subtitles",
}


def _merge_patch(current, changes):
    result = deepcopy(current)
    for key, value in changes.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = _merge_patch(result[key], value)
        else:
            result[key] = deepcopy(value)
    return result


def active_model_for(settings):
    if settings.get("translation_backend", USER_DEFAULTS["translation_backend"]) == LOCAL_BACKEND:
        return local_model_config(settings)
    models = settings.get("models", [])
    index = settings.get("active_model", USER_DEFAULTS["active_model"])
    if isinstance(index, int) and 0 <= index < len(models):
        return deepcopy(models[index])
    return None


@dataclass(frozen=True)
class CommitResult:
    success: bool
    restart_required: bool = False
    glossary_error: str | None = None
    error: str | None = None

    def __bool__(self):
        return self.success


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

    def __init__(self, config=None, saved_settings=None, *, path=None, glossary_path=None):
        self.persisted_changed = _Event()
        self.committed = _Event()
        self.settings_changed = _Event()
        self.model_changed = _Event()
        self._config = config
        self._path = path
        self._glossary_path = glossary_path or GLOSSARY_INDEX_FILE
        self._settings = deepcopy(saved_settings if saved_settings is not None else (store._load_saved_settings(path) or {}))
        store._migrate_settings(self._settings, migrate_periodic_timing=True)
        self._persisted = deepcopy(self._settings)
        self._startup_ui_lang = get_lang()
        self._started = False
        self._revision = 0
        self._publishing = False
        self._initial_published = False
        self._factory = self._install = None
        self._active = self._settings
        self._staged = None
        self.synchronize = None
        if config is not None:
            tc = config["translation"]
            default_models = [{
                "name": tc["model"], "api_base": tc["api_base"], "api_key": tc["api_key"],
                "model": tc["model"], "context_turns": tc.get("context_turns", API_MODEL_DEFAULTS["context_turns"]),
            }]
            models = self._settings.get("models")
            if not isinstance(models, list) or not models or not all(isinstance(m, dict) for m in models):
                self._settings["models"] = default_models
            index = self._settings.get("active_model")
            if type(index) is not int or not 0 <= index < len(self._settings["models"]):
                self._settings["active_model"] = USER_DEFAULTS["active_model"]
            if self._settings.get("ui_lang") not in dict(UI_LANGUAGES):
                self._settings["ui_lang"] = self._startup_ui_lang
            if self._settings.get("translation_backend") not in (LOCAL_BACKEND, OPENAI_PROFILE):
                self._settings["translation_backend"] = USER_DEFAULTS["translation_backend"]
            self._settings["translation_prompts"] = translation_prompts(self._settings)
            self._normalize(self._settings)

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

    def active_model(self):
        return active_model_for(self._settings)

    def _normalize(self, proposed):
        store._migrate_settings(proposed)
        proposed[ASR_LANGUAGE_MODELS_KEY] = normalize_asr_language_models(proposed.get(ASR_LANGUAGE_MODELS_KEY))
        if self._config is None:
            return
        models = proposed.get("models")
        index = proposed.get("active_model")
        if not isinstance(models, list) or not models or not all(isinstance(m, dict) for m in models):
            raise ValueError("Settings require at least one translation model")
        if type(index) is not int or not 0 <= index < len(models):
            raise ValueError("Invalid active model index")
        if proposed.get("translation_backend", USER_DEFAULTS["translation_backend"]) not in (LOCAL_BACKEND, OPENAI_PROFILE):
            raise ValueError("Invalid translation backend")
        proposed["target_language"] = target_language_selection(
            proposed.get("target_language", self._config["translation"]["target_language"]), active_model_for(proposed))
        asr_model = (proposed.get(CRISPASR_SETTINGS) or {}).get("asr_model") or ASR_DEFAULT
        proposed["asr_language"] = source_language_selection(
            proposed.get("asr_language", self._config["asr"].get("language")), asr_model)
        if "ui_lang" in proposed and proposed["ui_lang"] not in dict(UI_LANGUAGES):
            raise ValueError("Invalid UI language")
        proposed["translation_prompts"] = translation_prompts(proposed)
        proposed.setdefault("hide_same_language_subtitles", USER_DEFAULTS["hide_same_language_subtitles"])

    def _validate(self, proposed, previous, changes):
        if self._config is None:
            return
        if "models" in changes or proposed.get("models") != previous.get("models"):
            for model in proposed["models"]:
                validate_api(model)
        if LOCAL_BACKEND in changes or proposed.get(LOCAL_BACKEND) != previous.get(LOCAL_BACKEND):
            validate_local(proposed[LOCAL_BACKEND])
        if "timeout" in proposed and (type(proposed["timeout"]) is not int or not 1 <= proposed["timeout"] <= 60):
            raise ValueError("Invalid timeout")
        if proposed.get(CRISPASR_SETTINGS) != previous.get(CRISPASR_SETTINGS):
            # Reuse the inference configuration validator; no model is loaded.
            from livetranslate.asr.crispasr import ASRSettings
            ASRSettings.from_settings(proposed.get(CRISPASR_SETTINGS) or {}, proposed.get("asr_language"))
        if type(proposed.get("hide_same_language_subtitles")) is not bool:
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

    def initialize_effective(self, settings=None):
        """Resolve effective runtime defaults without writing user edits."""
        if self._started:
            raise RuntimeError("Settings already initialized")
        from livetranslate.config.normalize import startup_values
        proposed = startup_values(self._settings) if settings is None else deepcopy(settings)
        self._normalize(proposed)
        self._active = self._settings = proposed
        self._startup_key = (server_command(proposed), asr_restart_key(proposed), self._startup_ui_lang)
        self._started = True

    def _restart_key(self, settings):
        return (server_command(settings), asr_restart_key(settings), settings.get("ui_lang", self._startup_ui_lang))

    def bind_translator(self, factory, install):
        self._factory, self._install = factory, install

    def _model_changed(self, proposed):
        active = active_model_for(proposed)
        if not active:
            return False
        profile = active.get("prompt_profile", OPENAI_PROFILE)
        return (active != active_model_for(self._active)
                or (self._active.get("translation_prompts") or {}).get(profile)
                != (proposed.get("translation_prompts") or {}).get(profile))

    def _prepare(self, proposed, *, check_active=False):
        if self._config is None:
            return None
        model = active_model_for(proposed)
        # Exercise edited inactive transports as well. No network requests.
        for item in proposed["models"]:
            if item != model and item not in self._settings.get("models", []):
                close_translator(prepare_translator(self._config, proposed, item, self._factory))
        if check_active or self._model_changed(proposed):
            return prepare_translator(self._config, proposed, model, self._factory)
        return None

    def publish_initial(self):
        """Construct once, after the UI and pipeline have been connected."""
        if not self._initial_published:
            candidate = self._prepare(self._settings, check_active=True)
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
                       prepare_glossary=False, extra_changes=None, force_write=False, force_restart=False):
        """Merge a nested patch or a draft diff, validate, save once, then publish.

        Draft deletions are supported via baseline. Explicit extra_changes are
        included in the same transaction (e.g. reset window positions).
        """
        if self._publishing:
            log.warning("Ignoring reentrant settings submission during notification")
            return CommitResult(False)
        previous = self._settings
        try:
            if baseline is None:
                proposed = _merge_patch(previous, changes)
            else:
                proposed = store._merge_draft_changes(baseline, changes, previous)
                if changes.get("models") != baseline.get("models"):
                    proposed["active_model"] = changes.get("active_model", USER_DEFAULTS["active_model"])
            if extra_changes:
                proposed = _merge_patch(proposed, extra_changes)
            if (baseline is None and "active_model" in changes and origin != "setup"
                    and proposed.get("translation_backend") == LOCAL_BACKEND):
                raise ValueError("Cannot select an API model while the local backend is active")
            self._normalize(proposed)
            self._validate(proposed, previous, changes)
            restart = force_restart or (self._started and self._restart_key(proposed) != self._startup_key)
            local = proposed.get(LOCAL_BACKEND) or {}
            if LOCAL_BACKEND in proposed:
                proposed[LOCAL_BACKEND] = local
            previous_local = previous.get(LOCAL_BACKEND) or {}
            output = self._glossary_path
            compile_glossary = bool(str(local.get("glossary_path") or "").strip()) and (
                force_glossary or (prepare_glossary and glossary_needs_update(local, previous_local)))
            if proposed == previous and not force_write and not compile_glossary:
                return CommitResult(True, restart)
            candidate = self._prepare(proposed, check_active=force_write or restart)
        except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError) as error:
            log.warning("Invalid settings transaction: %s", error)
            return CommitResult(False, error=str(error) if isinstance(error, ValueError) else None)

        backups = {}
        if prepare_glossary or force_glossary:
            local.pop("host", None)
            try:
                if compile_glossary:
                    backups = backup_glossary_files(output)
                error = prepare_glossary_settings(
                    local, previous_local, output=output, force=force_glossary, backups=backups)
            except (OSError, ValueError, TypeError, RuntimeError) as exc:
                error = str(exc) or type(exc).__name__
            if error:
                # Compilation restores partially written artifacts. Never
                # publish the failed draft or its disabled flags.
                close_translator(candidate)
                return CommitResult(False, glossary_error=error)
        if proposed == previous and not force_write:
            close_translator(candidate)
            return CommitResult(True, restart)
        try:
            if not store._save_settings(proposed, self._path):
                raise OSError("Settings save failed")
        except (OSError, ValueError, TypeError) as error:
            close_translator(candidate)
            log.warning("Settings transaction failed: %s", error)
            if backups:
                try:
                    restore_glossary_files(backups)
                except OSError:
                    log.exception("Unable to restore glossary after failed settings save")
            return CommitResult(False, error=str(error) if isinstance(error, store.SettingsReadError) else None)

        self.discard_pending()
        self._settings = proposed
        self._persisted = deepcopy(proposed)
        self._revision += 1
        self._staged = (origin, restart, candidate)
        self.persisted_changed.emit(self.persisted_snapshot(), restart, self._revision)
        if self.synchronize is None or self.synchronize(self.persisted_snapshot(), restart, self._revision):
            self.activate_pending()
        return CommitResult(True, restart)

    def _publish(self, previous, current, origin, restart, candidate, *, initial=False):
        self._publishing = True
        try:
            changed = self._config is not None and (initial or self._model_changed(current))
            if changed and not restart and self._install is not None:
                self._install(candidate, current["target_language"])
                candidate = None  # ownership transferred to the pipeline
            if current != previous or initial:
                self.committed.emit(deepcopy(previous), deepcopy(current), origin)
            if restart or self._config is None:
                return
            self._active = current
            if changed:
                self.model_changed.emit(active_model_for(current))
            if initial or any(previous.get(key) != current.get(key) for key in _RUNTIME_KEYS):
                self.settings_changed.emit({key: deepcopy(current[key]) for key in _RUNTIME_KEYS if key in current})
        finally:
            close_translator(candidate)
            self._publishing = False
