"""Language catalogs and selection rules shared by the GUI and Gateway."""
from livetranslate.config.defaults import DEFAULT_SOURCE_LANGUAGE, DEFAULT_TARGET_LANGUAGE, HAAS_ASR_MODEL

SOURCE_LANGUAGES = (
    ("auto", None),  # Display name comes from t("asr_lang_auto")
    ("ja", "日本語"),
    ("en", "English"),
    ("zh", "中文"),
    ("ko", "한국어"),
    ("fr", "Français"),
    ("de", "Deutsch"),
    ("es", "Español"),
    ("pt", "Português"),
    ("it", "Italiano"),
    ("nl", "Nederlands"),
    ("pl", "Polski"),
    ("el", "Ελληνικά"),
    ("ar", "العربية"),
    ("vi", "Tiếng Việt"),
)

TARGET_LANGUAGES = (
    ("zh-hans", "简体中文"),
    ("zh-hant", "繁體中文"),
    ("en", "English"),
    ("ja", "日本語"),
    ("ko", "한국어"),
    ("fr", "Français"),
    ("de", "Deutsch"),
    ("it", "Italiano"),
    ("es", "Español"),
    ("pt", "Português"),
    ("ru", "Русский"),
    ("pl", "Polski"),
    ("cs", "Čeština"),
    ("nl", "Nederlands"),
    ("uk", "Українська"),
    ("ar", "العربية"),
    ("fa", "فارسی"),
    ("tr", "Türkçe"),
    ("he", "עברית"),
    ("hi", "हिन्दी"),
    ("bn", "বাংলা"),
    ("ur", "اردو"),
    ("gu", "ગુજરાતી"),
    ("ta", "தமிழ்"),
    ("te", "తెలుగు"),
    ("mr", "मराठी"),
    ("vi", "Tiếng Việt"),
    ("th", "ไทย"),
    ("ms", "Bahasa Melayu"),
    ("id", "Bahasa Indonesia"),
    ("tl", "Filipino"),
    ("km", "ភាសាខ្មែរ"),
    ("my", "မြန်မာဘာသာ"),
)

PLAMO_TARGET_CODES = (
    "ja", "en", "zh-hans", "zh-hant", "ko", "ar", "de", "es", "fr",
    "id", "it", "nl", "ru", "th", "vi",
)
_TARGET_NAMES = dict(TARGET_LANGUAGES)
PLAMO_TARGET_LANGUAGES = tuple((code, _TARGET_NAMES[code]) for code in PLAMO_TARGET_CODES)


def same_translation_language(source_lang, target_lang):
    return source_lang == target_lang or (
        source_lang == "zh" and target_lang in ("zh-hans", "zh-hant")
    )


def target_languages_for_model(model=None):
    model = model or {}
    if model.get("prompt_profile") == "plamo3" or "plamo" in str(model.get("model", "")).lower():
        return PLAMO_TARGET_LANGUAGES
    return TARGET_LANGUAGES


def source_languages_for_model(asr_model=None):
    """Return the source-language catalog supported by the selected ASR model."""
    if asr_model == HAAS_ASR_MODEL:
        return (("ja", dict(SOURCE_LANGUAGES)["ja"]),)
    return SOURCE_LANGUAGES


def source_language_selection(code, asr_model=None):
    """Normalize a source-language selection against the ASR model catalog."""
    catalog = source_languages_for_model(asr_model)
    if isinstance(code, str) and code in dict(catalog):
        return code
    return catalog[0][0] if len(catalog) == 1 else DEFAULT_SOURCE_LANGUAGE


def target_language_selection(code, model=None):
    """Keep a valid target-language selection from the current model catalog."""
    return code if isinstance(code, str) and code in dict(target_languages_for_model(model)) else DEFAULT_TARGET_LANGUAGE
