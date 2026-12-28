
from livetranslate.config.defaults import DEFAULT_TARGET_LANGUAGE, DEFAULT_SOURCE_LANGUAGE, DEFAULT_UI_LANGUAGE
from livetranslate.config.languages import (
    SOURCE_LANGUAGES, TARGET_LANGUAGES, PLAMO_TARGET_CODES, PLAMO_TARGET_LANGUAGES,
    source_language_selection, source_languages_for_model,
    target_language_selection, target_languages_for_model,
)
from livetranslate.assets import CRISPASR_TAG, CRISPASR_FEATURE_VERSION, LLAMA_TAG
import locale
import yaml

# Retain the language catalog/selection API for existing importers.
__all__ = [
    "DEFAULT_TARGET_LANGUAGE", "DEFAULT_SOURCE_LANGUAGE", "DEFAULT_UI_LANGUAGE",
    "SOURCE_LANGUAGES", "TARGET_LANGUAGES", "PLAMO_TARGET_CODES", "PLAMO_TARGET_LANGUAGES",
    "source_language_selection", "source_languages_for_model",
    "target_language_selection", "target_languages_for_model",
    "UI_LANGUAGES", "set_lang", "get_lang", "t",
]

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
    tags = {
        "{llama_tag}": LLAMA_TAG,
        "{crisp_tag}": CRISPASR_TAG,
        "{feature_tag}": "v" + ".".join(map(str, CRISPASR_FEATURE_VERSION)),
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
