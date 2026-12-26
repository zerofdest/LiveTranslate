"""Committed settings persistence and draft merge, without UI dependencies."""

import json
import logging
import time
from copy import deepcopy

from livetranslate.asr.local_settings import CRISPASR_SETTINGS
from livetranslate.config.defaults import HAAS_ASR_MODEL
from livetranslate.paths import SETTINGS_FILE
from livetranslate.storage.atomic import atomic_text

log = logging.getLogger("LiveTranslate.Settings")


def _migrate_settings(settings):
    """Update saved selections and drop retired preferences."""
    for key in ("auto_save_transcript", "save_asr_audio", "haas_previous_asr_model"):
        settings.pop(key, None)
    asr = settings.get(CRISPASR_SETTINGS)
    if isinstance(asr, dict) and asr.get("asr_model") == "haas-ja-v1.0":
        settings[CRISPASR_SETTINGS] = {**asr, "asr_model": HAAS_ASR_MODEL}
    return settings


def _load_saved_settings(path=None) -> dict | None:
    path = SETTINGS_FILE if path is None else path
    started = time.perf_counter()
    try:
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8-sig"))
            if not isinstance(data, dict):
                raise ValueError("Settings must be a JSON object")
            log.info("Loaded saved settings from %s (%.2f ms)", path, (time.perf_counter() - started) * 1000)
            return _migrate_settings(data)
    except Exception as e:
        log.warning(f"Failed to load settings: {e}")
    return None


def _save_settings(settings: dict, path=None) -> bool:
    path = SETTINGS_FILE if path is None else path
    try:
        atomic_text(path, json.dumps(_migrate_settings(dict(settings)), indent=2, ensure_ascii=False))
        log.info(f"Settings saved to {path}")
        return True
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
