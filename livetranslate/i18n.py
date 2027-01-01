"""Load localized UI strings and select the display language."""
import locale

import yaml

from livetranslate.assets import CRISPASR_TAG, LLAMA_TAG
from livetranslate.config.defaults import DEFAULT_UI_LANGUAGE
from livetranslate.paths import LOCALE_DIR

_strings: dict = {}
_lang = DEFAULT_UI_LANGUAGE

# UI languages are independent of ASR and translation languages.
UI_LANGUAGES = (
    ("en", "English"),
    ("zh", "简体中文"),
    ("zh_TW", "繁體中文"),
    ("ja", "日本語"),
)
UI_LANGUAGE_CODES = frozenset(code for code, _ in UI_LANGUAGES)


def _detect_system_lang() -> str:
    """Return the supported system UI language, or English."""
    lookup = getattr(locale, "getdefaultlocale", locale.getlocale)
    try:
        code, _ = lookup()
    except (locale.Error, OSError, ValueError):
        return DEFAULT_UI_LANGUAGE
    language, *variants = (code or "").lower().replace("-", "_").split("_")
    if language == "zh" and ("hant" in variants or (
        "hans" not in variants and {"tw", "hk", "mo"}.intersection(variants)
    )):
        return "zh_TW"
    return language if language in UI_LANGUAGE_CODES else DEFAULT_UI_LANGUAGE


def set_lang(lang: str):
    global _lang, _strings
    if not isinstance(lang, str) or lang not in UI_LANGUAGE_CODES or not (LOCALE_DIR / f"{lang}.yaml").is_file():
        lang = DEFAULT_UI_LANGUAGE
    f = LOCALE_DIR / f"{lang}.yaml"
    _strings = yaml.safe_load(f.read_text("utf-8")) or {}
    tags = {
        "{llama_tag}": LLAMA_TAG,
        "{crisp_tag}": CRISPASR_TAG,
    }
    for key, value in _strings.items():
        if isinstance(value, str):
            for token, tag in tags.items():
                value = value.replace(token, tag)
            _strings[key] = value
    _lang = lang


def get_lang() -> str:
    return _lang


def t(key: str) -> str:
    return _strings.get(key, key)


# Detect system language on import
set_lang(_detect_system_lang())
