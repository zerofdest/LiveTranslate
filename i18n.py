import locale
import yaml
from pathlib import Path

_strings: dict = {}
_lang = "en"
_dir = Path(__file__).parent / "i18n"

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
    return "en"


def set_lang(lang: str):
    global _lang, _strings
    if lang not in dict(UI_LANGUAGES) or not (_dir / f"{lang}.yaml").is_file():
        lang = "en"
    f = _dir / f"{lang}.yaml"
    _strings = yaml.safe_load(f.read_text("utf-8")) or {}
    _lang = lang


def get_lang() -> str:
    return _lang


def t(key: str) -> str:
    return _strings.get(key, key)


# Detect system language on import
set_lang(_detect_system_lang())

# Shared language list: (code, native_name)
LANGUAGES = [
    ("auto", None),  # display name comes from t("asr_lang_auto")
    ("ja", "日本語"),
    ("en", "English"),
    ("zh", "中文"),
    ("ko", "한국어"),
    ("fr", "Français"),
    ("de", "Deutsch"),
    ("es", "Español"),
    ("ru", "Русский"),
    ("pt", "Português"),
    ("it", "Italiano"),
    ("nl", "Nederlands"),
    ("pl", "Polski"),
    ("tr", "Türkçe"),
    ("ar", "العربية"),
    ("th", "ไทย"),
    ("vi", "Tiếng Việt"),
    ("id", "Bahasa Indonesia"),
    ("ms", "Bahasa Melayu"),
    ("hi", "हिन्दी"),
    ("uk", "Українська"),
    ("cs", "Čeština"),
    ("ro", "Română"),
    ("el", "Ελληνικά"),
    ("hu", "Magyar"),
    ("sv", "Svenska"),
    ("da", "Dansk"),
    ("fi", "Suomi"),
    ("no", "Norsk"),
    ("he", "עברית"),
]

# Common languages shown directly in tray menu (no submenu)
COMMON_LANG_CODES = {"auto", "ja", "en", "zh", "ko", "fr", "de", "es", "ru"}
