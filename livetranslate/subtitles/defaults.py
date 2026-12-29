"""Subtitle layout defaults."""

from livetranslate.config.defaults import (
    PERIODIC_ASR_KEY, PERIODIC_ASR_DEFAULT,
)
from livetranslate.asr.local_settings import CRISPASR_SETTINGS

from copy import deepcopy


def effective_subtitle_settings(settings):
    subtitle = settings.get("subtitle_mode") or {}
    if (settings.get(CRISPASR_SETTINGS) or {}).get(PERIODIC_ASR_KEY, PERIODIC_ASR_DEFAULT) is True:
        # Keep the user's normal sentence count and hold times for when Periodic is off.
        return {**subtitle, "sentences": 1, "min_display_ms_short": 0,
                "min_display_ms_medium": 0, "min_display_ms_long": 0}
    return subtitle


def _merge_settings(base, override):
    """Load current subtitle settings without rewriting line roles."""
    override = override or {}
    result = {key: deepcopy(override.get(key, value)) for key, value in base.items()}
    lines = result["lines"]
    if not isinstance(lines, list) or not all(isinstance(line, dict) for line in lines):
        result["lines"] = deepcopy(base["lines"])
    return result
