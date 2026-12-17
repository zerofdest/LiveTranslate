"""Subtitle line roles and translation selection, independent of Qt."""

PRIMARY_TRANSLATION = "primary_translation"
EXTRA_TRANSLATION = "translation"
LINE_LANGUAGE_VERSION = 1


def normalize_subtitle_lines(lines, legacy=False):
    """Migrate the first old translation line to the primary target role."""
    result = [dict(line) for line in lines]
    if legacy and not any(line.get("type") == PRIMARY_TRANSLATION for line in result):
        for line in result:
            if line.get("type") == EXTRA_TRANSLATION:
                line["type"] = PRIMARY_TRANSLATION
                break

    for line in result:
        if line.get("type") == PRIMARY_TRANSLATION:
            # Never store a fixed language on a primary translation line.
            line.pop("lang", None)
    return result


def extra_target_languages(lines):
    """Only explicitly configured, enabled extra lines can request translation."""
    return {
        line["lang"]
        for line in lines
        if line.get("enabled", True)
        and line.get("type") == EXTRA_TRANSLATION
        and line.get("lang")
    }


def subtitle_translation(line, translations):
    """Select the requested translation without substituting another language."""
    if line.get("type") == PRIMARY_TRANSLATION:
        if isinstance(translations, str):
            return translations
        if "" in translations:
            return translations[""] or ""
        # Compatibility with older callers supplying only one translation.
        if len(translations) == 1:
            return next(iter(translations.values())) or ""
        return ""
    if line.get("type") == EXTRA_TRANSLATION and isinstance(translations, dict):
        lang = line.get("lang")
        return (translations.get(lang) or "") if lang else ""
    return ""
