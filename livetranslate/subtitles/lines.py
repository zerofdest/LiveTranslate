"""Subtitle line roles used to request additional translations."""

from livetranslate.config.defaults import SUBTITLE_LINE_DEFAULTS

EXTRA_TRANSLATION = "translation"


def extra_target_languages(lines):
    """Only explicitly configured, enabled extra lines can request translation."""
    return {
        line["lang"]
        for line in lines
        if isinstance(line, dict) and line.get("enabled", SUBTITLE_LINE_DEFAULTS["enabled"])
        and line.get("type") == EXTRA_TRANSLATION
        and isinstance(line.get("lang"), str) and line["lang"]
    }

