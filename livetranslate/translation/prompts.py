"""Translation profiles and prompt presets."""

from livetranslate.config.defaults import PROMPT_DEFAULTS
from livetranslate.config.languages import SOURCE_NAMES, TARGET_NAMES


def format_translation_prompt(template, source_lang, target_lang, *, profile, warn):
    """Format the user's template, falling back once if its placeholders are invalid."""
    src = "" if source_lang == "auto" else SOURCE_NAMES.get(source_lang, source_lang)
    tgt = TARGET_NAMES.get(target_lang, target_lang)

    def render(value):
        if source_lang == "auto":
            value = value.replace(" {source_lang}", "")
        return value.format(source_lang=src, target_lang=tgt)

    try:
        return render(template)
    except (KeyError, IndexError, ValueError) as error:
        warn(f"Bad prompt template, falling back to profile default: {error}")
        return render(PROMPT_DEFAULTS[profile])


def translation_prompts(settings):
    """Load current per-profile templates with defaults for missing values."""
    saved = settings.get("translation_prompts")
    result = dict(PROMPT_DEFAULTS)
    if not isinstance(saved, dict):
        return result
    for profile in result:
        if isinstance(saved.get(profile), str):
            result[profile] = saved[profile]
    return result
