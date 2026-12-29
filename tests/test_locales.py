"""The editor and backend share one complete catalog for each UI language."""
from string import Formatter

import yaml

from livetranslate.config.defaults import (
    API_OVERRIDE_DEFAULTS, DEFAULT_ASR_LANGUAGE_MODELS, PROMPT_PRESETS, STYLE_PRESETS,
)
from livetranslate.i18n import UI_LANGUAGES
from livetranslate.paths import LOCALE_DIR


def _fields(text):
    return {key for _, key, _, _ in Formatter().parse(text) if key is not None}


def test_ui_catalogs_match_and_preserve_placeholders():
    catalogs = {lang: yaml.safe_load((LOCALE_DIR / f"{lang}.yaml").read_text(encoding="utf-8"))
                for lang, _ in UI_LANGUAGES}
    for lang, catalog in catalogs.items():
        assert catalog.keys() == catalogs["en"].keys(), lang
        for key, value in catalog.items():
            assert isinstance(value, str) and value.strip(), (lang, key)
            assert _fields(value) == _fields(catalogs["en"][key]), (lang, key)


def test_desktop_and_generated_ui_keys():
    catalog = yaml.safe_load((LOCALE_DIR / "en.yaml").read_text(encoding="utf-8"))
    required = {"window_log", "waiting_audio", "through_hint", "switch_model", "dismiss_reminder",
                "download_model", "setup_title"}
    groups = {
        "copy": ("original", "translation", "all"),
        "tab": ("vad_asr", "translation", "style", "subtitle", "benchmark", "changelog"),
        "preset": STYLE_PRESETS,
        "prompt": PROMPT_PRESETS,
        "asr_language_model": DEFAULT_ASR_LANGUAGE_MODELS,
        "subwin_align": ("left", "center", "right"),
        "subwin_anim": ("none", "fade", "slide_up", "slide_down", "slide_left", "slide_right"),
        "subwin": ("entry_anim", "exit_anim", "min_display_ms_short", "min_display_ms_medium",
                   "min_display_ms_long"),
        "label": (*API_OVERRIDE_DEFAULTS, "input_price", "output_price", "original_font", "original_font_size",
                  "original_color", "translation_font", "translation_font_size", "translation_color",
                  "bg_color", "bg_opacity", "header_color", "header_opacity"),
        "proxy": ("none", "system", "custom"),
        "thinking_style": ("auto", "deepseek", "qwen", "vllm", "openai", "off"),
        "local_version": ("ok", "old", "update", "failed"),
        "crispasr_version": ("ok", "old", "update", "failed"),
        "setup": ("japanese", "multilingual"),
    }
    required.update(f"{prefix}_{suffix}" for prefix, suffixes in groups.items() for suffix in suffixes)
    assert not required.difference(catalog)
