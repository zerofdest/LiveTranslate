
from livetranslate.config.defaults import DEFAULT_TARGET_LANGUAGE, DEFAULT_SOURCE_LANGUAGE, DEFAULT_UI_LANGUAGE
import locale
import yaml

_strings: dict = {}
_lang = DEFAULT_UI_LANGUAGE
from livetranslate.paths import LOCALE_DIR as _dir

# UI languages are independent of ASR and translation languages.
UI_LANGUAGES = (
    ("en", "English"),
    ("zh", "简体中文"),
    ("zh_TW", "繁體中文"),
    ("ja", "日本語"),
)


def _detect_system_lang() -> str:
    """Return the supported system UI language, or English."""
    try:
        lang_code = (locale.getdefaultlocale()[0] or "").lower()
        language, *variants = lang_code.replace("-", "_").split("_")
        if language == "zh":
            if "hant" in variants or (
                "hans" not in variants and {"tw", "hk", "mo"}.intersection(variants)
            ):
                return "zh_TW"
            return "zh"
        if language == "ja":
            return "ja"
    except Exception:
        pass
    return DEFAULT_UI_LANGUAGE


def set_lang(lang: str):
    global _lang, _strings
    if lang not in dict(UI_LANGUAGES) or not (_dir / f"{lang}.yaml").is_file():
        lang = DEFAULT_UI_LANGUAGE
    f = _dir / f"{lang}.yaml"
    _strings = yaml.safe_load(f.read_text("utf-8")) or {}
    _lang = lang


def get_lang() -> str:
    return _lang


def t(key: str) -> str:
    return _strings.get(key, key)


# Detect system language on import
set_lang(_detect_system_lang())

# ASR and translation selectors use independent catalogs.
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


def target_languages_for_model(model=None):
    model = model or {}
    if model.get("prompt_profile") == "plamo3" or "plamo" in str(model.get("model", "")).lower():
        return PLAMO_TARGET_LANGUAGES
    return TARGET_LANGUAGES


def source_languages_for_model(asr_model=None):
    """Return the source-language catalog supported by the selected ASR model."""
    if asr_model == "haas-ja-v1.0":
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
