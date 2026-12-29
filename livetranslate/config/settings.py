"""Committed settings persistence, without UI dependencies."""

import json
import logging
import time
from pathlib import Path

from livetranslate.paths import SETTINGS_FILE
from livetranslate.storage.atomic import atomic_text

log = logging.getLogger("LiveTranslate.Settings")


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
    return data


def _save_settings(settings: dict, path=None) -> bool:
    path = SETTINGS_FILE if path is None else Path(path)
    try:
        text = json.dumps(settings, indent=2, ensure_ascii=False, allow_nan=False)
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
