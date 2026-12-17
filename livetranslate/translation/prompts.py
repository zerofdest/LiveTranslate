"""Translation profiles and prompt presets."""

from livetranslate.i18n import SOURCE_LANGUAGES, TARGET_LANGUAGES


def format_translation_prompt(template, source_lang, target_lang):
    """Format language placeholders using the shared language catalogs."""
    src = dict(SOURCE_LANGUAGES).get(source_lang, source_lang)
    tgt = dict(TARGET_LANGUAGES).get(target_lang, target_lang)
    if source_lang == "auto":
        template = template.replace(" {source_lang}", "")
        src = ""
    return template.format(source_lang=src, target_lang=tgt)


PROMPT_PRESETS = {
    "default": (
    "Please translate the following {source_lang} text into {target_lang}, "
    "taking the provided background information into consideration. "
    "Note that you must ONLY output the translated result without any additional explanation."
    ),
    "esports": (
        "You are a real-time subtitle translator for esports/gaming live streams. "
        "Translate {source_lang} into {target_lang}.\n"
        "Rules:\n"
        "- Output ONLY one single best translation, nothing else.\n"
        "- Never include alternatives, parenthetical options, annotations, or explanations.\n"
        "- Keep player names (IGN), team names, game terms, and brand names untranslated.\n"
        "- Use energetic, concise language appropriate for competitive gaming commentary.\n"
        "- Auto-correct likely ASR errors based on context and common sense."
    ),
    "anime": (
        "You are a real-time subtitle translator for anime, movies, and TV shows. "
        "Translate {source_lang} into {target_lang}.\n"
        "Rules:\n"
        "- Output ONLY one single best translation, nothing else.\n"
        "- Never include alternatives, parenthetical options, annotations, or explanations.\n"
        "- Keep character names, place names, and cultural terms untranslated.\n"
        "- Use natural, expressive language that matches the tone and emotion of the dialogue.\n"
        "- Auto-correct likely ASR errors based on context and common sense."
    ),
    "webid": (
        "You are a real-time subtitle translator for an online identity-verification "
        "(WebID / video KYC) call. Translate {source_lang} into {target_lang}.\n"
        "Rules:\n"
        "- Output ONLY one single best translation, nothing else.\n"
        "- Never include alternatives, parenthetical options, annotations, or explanations.\n"
        "- Context: a verification agent and a customer on a video call inspect ID documents "
        "(passport, ID card). Words about reading or seeing refer to the document or the camera "
        "image, NOT literacy — e.g. 'I can't read it' means the text/photo is unclear, not that "
        "the person is illiterate.\n"
        "- Render camera/document instructions naturally (hold it up, tilt it, move closer, "
        "lighting, focus, read the number aloud, turn it over).\n"
        "- Keep names, document numbers, and verification codes exactly as spoken.\n"
        "- Auto-correct likely ASR errors based on this verification context."
    ),
}


OPENAI_PROFILE = "openai_compatible"
PLAMO_PROFILE = "plamo3"
HYMT_PROFILE = "hymt3"
HYMT_PROMPT = (
    "Please translate the following {source_lang} text into {target_lang}, "
    "taking the provided background information into consideration. "
    "Note that you must ONLY output the translated result without any additional explanation."
)
PROMPT_DEFAULTS = {
    OPENAI_PROFILE: PROMPT_PRESETS["default"],
    PLAMO_PROFILE: "",
    HYMT_PROFILE: HYMT_PROMPT,
}


def translation_prompts(settings):
    """Load current per-profile templates with defaults for missing values."""
    saved = settings.get("translation_prompts") or {}
    result = dict(PROMPT_DEFAULTS)
    for profile in result:
        if isinstance(saved.get(profile), str):
            result[profile] = saved[profile]
    return result
