"""Committed settings persistence and draft merge, without UI dependencies."""

import json
import logging
import time
from copy import deepcopy
from pathlib import Path

from livetranslate.asr.local_settings import CRISPASR_SETTINGS
from livetranslate.config.defaults import (
    HAAS_ASR_MODEL, VAD_DEFAULT, PERIODIC_ASR_DEFAULTS, PERIODIC_INTERVAL_STEP_MS,
)
from livetranslate.paths import SETTINGS_FILE
from livetranslate.storage.atomic import atomic_text

log = logging.getLogger("LiveTranslate.Settings")


def _migrate_settings(settings, *, migrate_periodic_timing=False):
    """Update saved selections and drop retired preferences."""
    for key in ("auto_save_transcript", "save_asr_audio", "haas_previous_asr_model"):
        settings.pop(key, None)
    asr = settings.get(CRISPASR_SETTINGS)
    if isinstance(asr, dict):
        asr = {**asr, "vad_model": VAD_DEFAULT}
        # Keep the existing ASR directory (or its default). Both model types
        # now use it; never move or delete files from the retired VAD folder.
        asr.pop("vad_model_path", None)
        if asr.get("asr_model") == "haas-ja-v1.0":
            asr["asr_model"] = HAAS_ASR_MODEL
        periodic = asr.get("periodic_asr_parameters")
        interval = periodic.get("periodic_interval_ms") if isinstance(periodic, dict) else None
        if migrate_periodic_timing and type(interval) is int and interval > 0:
            # Old saved defaults become 2000 ms. Other valid 32 ms values
            # move down to the new grid; new invalid edits still fail validation.
            if interval == 2048:
                interval = PERIODIC_ASR_DEFAULTS["periodic_interval_ms"]
            elif interval % 32 == 0:
                step = PERIODIC_INTERVAL_STEP_MS
                interval = max(step, interval // step * step)
            asr["periodic_asr_parameters"] = {**periodic, "periodic_interval_ms": interval}
        settings[CRISPASR_SETTINGS] = asr
    return settings


class SettingsReadError(OSError):
    """Existing settings must be preserved until the user repairs or backs them up."""

    def __init__(self, path, reason, *, contents=None):
        from livetranslate.i18n import t

        self.path = path
        self.reason = str(reason)
        self.contents = contents  # Only malformed files with a complete read can be backed up.
        super().__init__(t("settings_read_failed").format(path=path, error=self.reason))


def settings_file_present(path):
    """Distinguish missing files from inaccessible files and broken symlinks."""
    try:
        path.lstat()
    except FileNotFoundError:
        return False
    except OSError as exc:
        raise SettingsReadError(path, exc) from exc
    return True


def _invalid_number(value):
    raise ValueError(f"Invalid JSON number: {value}")


def _read_settings(path):
    try:
        raw = path.read_bytes()
    except OSError as exc:
        if isinstance(exc, FileNotFoundError) and not settings_file_present(path):
            return None
        raise SettingsReadError(path, exc) from exc
    try:
        data = json.loads(raw.decode("utf-8-sig"), parse_constant=_invalid_number)
        if not isinstance(data, dict):
            raise ValueError("Settings must be a JSON object")
        return data
    except (ValueError, RecursionError) as exc:
        raise SettingsReadError(path, exc, contents=raw) from exc


def _load_saved_settings(path=None) -> dict | None:
    """None denotes an absent file only. A failed read must abort startup."""
    path = SETTINGS_FILE if path is None else Path(path)
    started = time.perf_counter()
    data = _read_settings(path)
    if data is None:
        return None
    log.info("Loaded saved settings from %s (%.2f ms)", path, (time.perf_counter() - started) * 1000)
    return _migrate_settings(data, migrate_periodic_timing=True)


def _save_settings(settings: dict, path=None) -> bool:
    path = SETTINGS_FILE if path is None else Path(path)
    try:
        text = json.dumps(_migrate_settings(dict(settings)), indent=2, ensure_ascii=False, allow_nan=False)
        # A window move may save settings long after the initial read. Check
        # the live file again immediately before publishing the staged copy.
        atomic_text(path, text, before_replace=_read_settings)
        log.info(f"Settings saved to {path}")
        return True
    except SettingsReadError:
        raise
    except Exception as e:
        log.warning(f"Failed to save settings: {e}")
        return False


def _merge_draft_changes(baseline, draft, committed):
    """Merge edited fields only, preserving independent changes made outside Settings."""
    result = deepcopy(committed)
    for key in baseline.keys() - draft.keys():
        result.pop(key, None)
    for key, value in draft.items():
        if key in baseline and value == baseline[key]:
            continue
        if isinstance(value, dict) and isinstance(baseline.get(key), dict) and isinstance(committed.get(key), dict):
            result[key] = _merge_draft_changes(baseline[key], value, committed[key])
        else:
            result[key] = deepcopy(value)
    return result
