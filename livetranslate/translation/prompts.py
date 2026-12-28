"""Translation profiles and prompt presets."""

from livetranslate.config.defaults import PROMPT_PRESETS, OPENAI_PROFILE, PLAMO_PROFILE, HYMT_PROFILE, HYMT_PROMPT, PROMPT_DEFAULTS

from livetranslate.config.languages import SOURCE_LANGUAGES, TARGET_LANGUAGES

__all__ = [
    "PROMPT_PRESETS", "OPENAI_PROFILE", "PLAMO_PROFILE", "HYMT_PROFILE",
    "HYMT_PROMPT", "PROMPT_DEFAULTS", "format_translation_prompt", "translation_prompts",
]


def format_translation_prompt(template, source_lang, target_lang):
    """Format language placeholders using the shared language catalogs."""
    src = dict(SOURCE_LANGUAGES).get(source_lang, source_lang)
    tgt = dict(TARGET_LANGUAGES).get(target_lang, target_lang)
    if source_lang == "auto":
        template = template.replace(" {source_lang}", "")
        src = ""
    return template.format(source_lang=src, target_lang=tgt)


def translation_prompts(settings):
    """Load current per-profile templates with defaults for missing values."""
    saved = settings.get("translation_prompts") or {}
    result = dict(PROMPT_DEFAULTS)
    for profile in result:
        if isinstance(saved.get(profile), str):
            result[profile] = saved[profile]
    return result
