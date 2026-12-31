"""Translation profiles and prompt presets."""

from livetranslate.config.defaults import PROMPT_DEFAULTS
from livetranslate.config.languages import SOURCE_NAMES, TARGET_NAMES


def format_translation_prompt(template, source_lang, target_lang):
    """Format language placeholders using the shared language catalogs."""
    src = SOURCE_NAMES.get(source_lang, source_lang)
    tgt = TARGET_NAMES.get(target_lang, target_lang)
    if source_lang == "auto":
        template = template.replace(" {source_lang}", "")
        src = ""
    return template.format(source_lang=src, target_lang=tgt)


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
