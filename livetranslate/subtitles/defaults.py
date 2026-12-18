"""Subtitle layout defaults, independent of Qt."""

from livetranslate.config.defaults import DEFAULT_SUBTITLE_WIN_SETTINGS

from copy import deepcopy


def _merge_settings(base, override):
    """Load current subtitle settings without rewriting line roles."""
    override = override or {}
    result = {key: deepcopy(override.get(key, value)) for key, value in base.items()}
    if not isinstance(result["lines"], list):
        result["lines"] = deepcopy(base["lines"])
    return result
