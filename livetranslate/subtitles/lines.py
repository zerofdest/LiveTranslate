"""Subtitle line roles and translation selection, independent of Qt."""

from livetranslate.config.defaults import SUBTITLE_LINE_DEFAULTS

PRIMARY_TRANSLATION = "primary_translation"
EXTRA_TRANSLATION = "translation"


def extra_target_languages(lines):
    """Only explicitly configured, enabled extra lines can request translation."""
    return {
        line["lang"]
        for line in lines
        if line.get("enabled", SUBTITLE_LINE_DEFAULTS["enabled"])
        and line.get("type") == EXTRA_TRANSLATION
        and line.get("lang")
    }


def subtitle_translation(line, translations):
    """Select the requested translation without substituting another language."""
    if not isinstance(translations, dict):
        return ""
    if line.get("type") == PRIMARY_TRANSLATION:
        return translations.get("") or ""
    if line.get("type") == EXTRA_TRANSLATION:
        lang = line.get("lang")
        return (translations.get(lang) or "") if lang else ""
    return ""
