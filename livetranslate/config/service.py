"""Single transaction boundary for committed settings and post-save notifications."""
from copy import deepcopy
from dataclasses import dataclass
import logging

from PyQt6.QtCore import QObject, pyqtSignal

from livetranslate.config import settings as store
from livetranslate.config.defaults import API_MODEL_DEFAULTS, USER_DEFAULTS
from livetranslate.asr.local_settings import ASR_DEFAULT, CRISPASR_SETTINGS, asr_restart_key
from livetranslate.i18n import get_lang, source_language_selection, target_language_selection, UI_LANGUAGES
from livetranslate.translation.local.config import LOCAL_BACKEND, local_model_config, server_command
from livetranslate.translation.prompts import OPENAI_PROFILE, translation_prompts
from livetranslate.translation.glossary import (
    GLOSSARY_INDEX_FILE, glossary_needs_update,
    prepare_glossary_settings, _restore_glossary_file,
)

log = logging.getLogger("LiveTranslate.Settings")

_RUNTIME_KEYS = {
    "asr_language", CRISPASR_SETTINGS, "audio_device", "mic_device", "timeout",
    "auto_save_transcript", "style", "target_language",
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


def model_list_for(settings):
    if settings.get("translation_backend", USER_DEFAULTS["translation_backend"]) == LOCAL_BACKEND:
        return [local_model_config(settings)], 0
    return deepcopy(settings.get("models", [])), settings.get("active_model", USER_DEFAULTS["active_model"])


@dataclass(frozen=True)
class CommitResult:
    success: bool
    restart_required: bool = False
    glossary_error: str | None = None

    def __bool__(self):
        return self.success


class SettingsService(QObject):
    """Own the effective committed snapshot. All calls are on the GUI thread
    (or in the launcher before GUI startup); readers receive independent copies.
    """
    persisted_changed = pyqtSignal(dict, bool, int)  # saved snapshot, restart, revision
    committed = pyqtSignal(dict, dict, str)  # previous, current, origin
    settings_changed = pyqtSignal(dict)
    models_list_changed = pyqtSignal(list, int)
    model_changed = pyqtSignal(dict)
    restart_requested = pyqtSignal()
    glossary_warning = pyqtSignal(str)

    def __init__(self, config=None, saved_settings=None, *, path=None, glossary_path=None):
        super().__init__()
        self._config = config
        self._path = path
        self._glossary_path = glossary_path or GLOSSARY_INDEX_FILE
        self._settings = deepcopy(saved_settings if saved_settings is not None else (store._load_saved_settings(path) or {}))
        self._persisted = deepcopy(self._settings)
        self._startup_ui_lang = get_lang()
        self._started = False
        self._revision = 0
        self._publishing = False
        self._initial_published = False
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

    @property
    def initialized(self):
        return self._started

    def snapshot(self):
        """Mutable full copy for draft/edit transactions only."""
        return deepcopy(self._settings)

    create_draft = snapshot

    def get(self, key, default=None):
        """Read only the requested field, protecting nested mutable values."""
        return deepcopy(self._settings.get(key, default))

    def select(self, *keys):
        return {key: self.get(key) for key in keys if key in self._settings}

    def model_list(self):
        return model_list_for(self._settings)

    def persisted_snapshot(self):
        return deepcopy(self._persisted)

    def active_model(self):
        return active_model_for(self._settings)

    def _normalize(self, proposed):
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

    def _validate(self, proposed, previous):
        if self._config is None:
            return
        if proposed.get("models") != previous.get("models"):
            for model in proposed["models"]:
                if not all(isinstance(model.get(key), str) for key in ("name", "model", "api_base", "api_key")) or not model["name"] or not model["model"]:
                    raise ValueError("Incomplete translation model configuration")
        if proposed.get(CRISPASR_SETTINGS) != previous.get(CRISPASR_SETTINGS):
            # Reuse the inference configuration validator; no model is loaded.
            from livetranslate.asr.crispasr import ASRSettings
            ASRSettings.from_settings(proposed.get(CRISPASR_SETTINGS) or {}, proposed.get("asr_language"))
        for key in ("overlay_w", "overlay_h", "timeout"):
            if key in proposed and (type(proposed[key]) is not int or proposed[key] <= 0):
                raise ValueError(f"Invalid {key}")
        local = proposed.get(LOCAL_BACKEND) or {}
        if "context_turns" in local and (type(local["context_turns"]) is not int or not 0 <= local["context_turns"] <= 20):
            raise ValueError("Invalid local context count")
        subtitle = proposed.get("subtitle_mode") or {}
        for key in ("enabled", "click_through"):
            if key in subtitle and type(subtitle[key]) is not bool:
                raise ValueError(f"Invalid subtitle {key}")
        for key in ("window_x", "window_y"):
            if subtitle.get(key) is not None and type(subtitle[key]) is not int:
                raise ValueError(f"Invalid subtitle {key}")
        for key in ("overlay_x", "overlay_y"):
            if proposed.get(key) is not None and type(proposed[key]) is not int:
                raise ValueError(f"Invalid {key}")

    def initialize_effective(self, settings=None):
        """Resolve effective runtime defaults without writing user edits."""
        if self._started:
            raise RuntimeError("Settings already initialized")
        from livetranslate.config.normalize import startup_values
        proposed = startup_values(self._settings) if settings is None else deepcopy(settings)
        self._normalize(proposed)
        self._settings = proposed
        self._startup_key = (server_command(proposed), asr_restart_key(proposed), self._startup_ui_lang)
        self._started = True

    def _restart_key(self, settings):
        return (server_command(settings), asr_restart_key(settings), settings.get("ui_lang", self._startup_ui_lang))

    def publish_initial(self):
        """Notify consumers once after the UI/runtime have been connected."""
        if not self._initial_published:
            self._initial_published = True
            self._publish({}, self._settings, "startup", False, initial=True)

    def commit_changes(self, changes, *, baseline=None, origin="external", force_glossary=False,
                       prepare_glossary=False, extra_changes=None, force_write=False):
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
            self._validate(proposed, previous)
            restart = self._started and self._restart_key(proposed) != self._startup_key
            local = proposed.get(LOCAL_BACKEND) or {}
            if LOCAL_BACKEND in proposed:
                proposed[LOCAL_BACKEND] = local
            previous_local = previous.get(LOCAL_BACKEND) or {}
            output = self._glossary_path
            compile_glossary = (
                (prepare_glossary or force_glossary)
                and bool(str(local.get("glossary_path") or "").strip())
                and glossary_needs_update(local, previous_local, force=force_glossary)
            )
            backup = output.read_bytes() if compile_glossary and output.exists() else None
        except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
            log.warning("Invalid settings transaction: %s", error)
            return CommitResult(False)

        # A displayed draft may include resolved defaults, but Confirm without
        # edits does not persist them or trigger an IPC update.
        if proposed == previous and not force_write and not force_glossary and not compile_glossary:
            if restart:
                self.restart_requested.emit()
            return CommitResult(True, restart)
        glossary_error = None
        try:
            if prepare_glossary or force_glossary:
                local.pop("host", None)
                glossary_error = prepare_glossary_settings(local, previous_local, output=output, force=force_glossary)
            if proposed == previous and not force_write:
                if restart:
                    self.restart_requested.emit()
                return CommitResult(True, restart, glossary_error)
            if not store._save_settings(proposed, self._path):
                raise OSError("Settings save failed")
        except (OSError, ValueError, TypeError) as error:
            log.warning("Settings transaction failed: %s", error)
            if compile_glossary:
                try:
                    _restore_glossary_file(backup, output)
                except OSError:
                    log.exception("Unable to restore glossary after failed settings save")
            return CommitResult(False)

        self._settings = proposed
        self._persisted = deepcopy(proposed)
        self._revision += 1
        self.persisted_changed.emit(self.persisted_snapshot(), restart, self._revision)
        if proposed != previous:
            self._publish(previous, proposed, origin, restart)
        if glossary_error:
            self.glossary_warning.emit(glossary_error)
        if restart:
            self.restart_requested.emit()
        return CommitResult(True, restart, glossary_error)

    def _publish(self, previous, current, origin, restart, *, initial=False):
        self._publishing = True
        try:
            self.committed.emit(deepcopy(previous), deepcopy(current), origin)
            if restart or self._config is None:
                # Restart-bound settings must never be hot-applied.
                return
            if initial or model_list_for(previous) != model_list_for(current):
                self.models_list_changed.emit(*model_list_for(current))
            active = active_model_for(current)
            if active:
                profile = active.get("prompt_profile", OPENAI_PROFILE)
                if (initial or active != active_model_for(previous)
                        or (previous.get("translation_prompts") or {}).get(profile)
                        != (current.get("translation_prompts") or {}).get(profile)):
                    self.model_changed.emit(active)
            if initial or any(previous.get(key) != current.get(key) for key in _RUNTIME_KEYS):
                self.settings_changed.emit({key: deepcopy(current[key]) for key in _RUNTIME_KEYS if key in current})
        finally:
            self._publishing = False
