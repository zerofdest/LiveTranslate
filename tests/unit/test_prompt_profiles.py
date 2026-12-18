"""Regression tests for independent translation prompts and local request assembly."""

import pytest

import livetranslate.translation.translator as translator_module

from livetranslate.translation.prompts import (HYMT_PROFILE, HYMT_PROMPT, OPENAI_PROFILE,
                        PLAMO_PROFILE, PROMPT_DEFAULTS, PROMPT_PRESETS, translation_prompts)
from livetranslate.translation.translator import Translator


def make_translator(monkeypatch, profile, **kwargs):
    monkeypatch.setattr(translator_module, "make_openai_client", lambda *a, **k: object())
    return Translator("http://localhost:9999/" + ("translate" if profile == PLAMO_PROFILE else "v1"), "", "local",
                      prompt_profile=profile, thinking_style="off", **kwargs)


def test_current_prompt_defaults():
    assert translation_prompts({"system_prompt": "unused old prompt"}) == PROMPT_DEFAULTS
    saved = {**PROMPT_DEFAULTS, PLAMO_PROFILE: "custom", HYMT_PROFILE: ""}
    assert translation_prompts({"translation_prompts": saved}) == saved
    assert translation_prompts({}) == PROMPT_DEFAULTS


def test_saved_profile_is_not_rewritten():
    custom = "Translate to {target_lang}: {source_text}"
    saved = {OPENAI_PROFILE: "API custom", PLAMO_PROFILE: "PLaMo custom", HYMT_PROFILE: custom}
    assert translation_prompts({"translation_prompts": saved}) == saved


def test_openai_default_messages(monkeypatch):
    translator = make_translator(monkeypatch, OPENAI_PROFILE, target_language="en")
    prompt = translator._build_system_prompt("ja")
    assert translator._build_messages(prompt, "こんにちは") == [
        {"role": "system", "content": PROMPT_PRESETS["default"].format(source_lang="日本語", target_lang="English")},
        {"role": "user", "content": "こんにちは"},
    ]


def test_plamo_only_google_request(monkeypatch):
    from unittest.mock import Mock
    request = Mock(return_value={"sentences": [{"trans": "translated"}]})
    monkeypatch.setattr(translator_module, "request_google", request)
    translator = make_translator(monkeypatch, PLAMO_PROFILE, system_prompt="Local only", target_language="zh-TW")
    assert translator._client is None
    assert translator.translate("こんにちは", "ja") == "translated"
    request.assert_called_once_with("http://localhost:9999/translate", "こんにちは", "ja", "zh-TW", 10)
    with pytest.raises(RuntimeError):
        translator._build_request_kwargs("", "こんにちは", source_language="ja")


@pytest.mark.parametrize("profile_prompt", [None, HYMT_PROMPT, "bad {unknown}", "Legacy {source_text}"])
def test_hymt_user_template(monkeypatch, profile_prompt):
    translator = make_translator(monkeypatch, HYMT_PROFILE, system_prompt=profile_prompt, target_language="zh-hant")
    source = "こんにちは {source_text}"
    prompt = translator._build_system_prompt("ja")
    expected = HYMT_PROMPT.format(source_lang="日本語", target_lang="繁體中文")
    assert prompt == expected
    request = translator._build_request_kwargs(prompt, source)
    assert request["prompt"] == (
        "<｜hy_begin▁of▁sentence｜><｜hy_User｜>" + expected
        + "\n\n[Source Text]\n" + source + "<｜hy_Assistant｜>")
    assert "messages" not in request
    assert request["stream"] is False
    clone = translator.with_target_language("en")
    assert clone._build_request_kwargs(clone._build_system_prompt("ja"), source)["prompt"] == (
        "<｜hy_begin▁of▁sentence｜><｜hy_User｜>"
        + HYMT_PROMPT.format(source_lang="日本語", target_lang="English")
        + "\n\n[Source Text]\n" + source + "<｜hy_Assistant｜>")


def test_hymt_custom_and_empty_prompt(monkeypatch):
    translator = make_translator(monkeypatch, HYMT_PROFILE, system_prompt="Custom {target_lang}", target_language="en")
    assert translator._build_request_kwargs(translator._build_system_prompt("ja"), "原文")["prompt"] == (
        "<｜hy_begin▁of▁sentence｜><｜hy_User｜>Custom English\n\n[Source Text]\n原文<｜hy_Assistant｜>")
    translator = make_translator(monkeypatch, HYMT_PROFILE, system_prompt="")
    assert translator._build_request_kwargs(translator._build_system_prompt("ja"), "原文")["prompt"] == (
        "<｜hy_begin▁of▁sentence｜><｜hy_User｜>[Source Text]\n原文<｜hy_Assistant｜>")
