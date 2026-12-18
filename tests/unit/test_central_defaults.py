"""Mutable settings copies must not modify shipped defaults."""
from livetranslate.config import defaults
from livetranslate.subtitles.defaults import _merge_settings
from livetranslate.translation.prompts import translation_prompts


def test_subtitle_and_prompt_defaults_do_not_leak_mutations():
    original_font = defaults.DEFAULT_SUBTITLE_WIN_SETTINGS["lines"][0]["font_size"]
    result = _merge_settings(defaults.DEFAULT_SUBTITLE_WIN_SETTINGS, {"bg_opacity": 0})
    assert result["bg_opacity"] == 0
    result["lines"][0]["font_size"] = 999
    assert defaults.DEFAULT_SUBTITLE_WIN_SETTINGS["lines"][0]["font_size"] == original_font
    prompts = translation_prompts({})
    prompts["hymt3"] = "modified"
    assert translation_prompts({}) == defaults.PROMPT_DEFAULTS
    assert translation_prompts({"translation_prompts": {"hymt3": ""}})["hymt3"] == ""
