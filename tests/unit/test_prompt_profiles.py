"""Regression tests for independent translation prompts and local request assembly."""

import pytest

import livetranslate.translation.translator as translator_module

from livetranslate.translation.local.config import LOCAL_BACKEND, local_model_config, server_command
from livetranslate.translation.local.catalog import PLAMO_MODEL, PLAMO_08B_MODEL, PLAMO_8B_MODEL, HYMT_18B_MODELS, HYMT_7B_MODELS
from livetranslate.translation.prompts import (DEFAULT_PROMPT, HYMT_PROFILE, HYMT_PROMPT, OPENAI_PROFILE,
                        PLAMO_PROFILE, PROMPT_DEFAULTS, PROMPT_PRESETS, translation_prompts)
from livetranslate.translation.translator import Translator


def make_translator(monkeypatch, profile, **kwargs):
    monkeypatch.setattr(translator_module, "make_openai_client", lambda *a, **k: object())
    return Translator("http://localhost:9999/" + ("translate" if profile == PLAMO_PROFILE else "v1"), "", "local",
                      prompt_profile=profile, thinking_style="off", **kwargs)


def test_defaults_and_migration():
    assert translation_prompts({}) == PROMPT_DEFAULTS
    assert PROMPT_DEFAULTS[OPENAI_PROFILE] == PROMPT_PRESETS["daily"]
    assert PROMPT_DEFAULTS[PLAMO_PROFILE] == ""
    assert PROMPT_DEFAULTS[HYMT_PROFILE] == (
        "Translate the following text from {source_lang} into {target_lang}. Note that you should only "
        "output the translated result without any additional explanation:"
    )
    assert translation_prompts({"system_prompt": DEFAULT_PROMPT}) == PROMPT_DEFAULTS
    migrated = translation_prompts({"system_prompt": "legacy"})
    assert migrated == {**PROMPT_DEFAULTS, OPENAI_PROFILE: "legacy"}
    saved = {**migrated, PLAMO_PROFILE: "custom", HYMT_PROFILE: ""}
    assert translation_prompts({"translation_prompts": saved, "system_prompt": "old"}) == saved
    assert translation_prompts({}) == PROMPT_DEFAULTS


def test_hymt_previous_default_migration():
    old_default = (
        "Translate the following text into {target_lang}. Note that you should only "
        "output the translated result without any additional explanation:\n{source_text}"
    )
    saved = {OPENAI_PROFILE: "API custom", PLAMO_PROFILE: "PLaMo custom", HYMT_PROFILE: old_default}
    assert translation_prompts({"translation_prompts": saved}) == {**saved, HYMT_PROFILE: HYMT_PROMPT}
    assert saved[HYMT_PROFILE] == old_default
    saved[HYMT_PROFILE] = "Custom {source_lang} {target_lang}"
    assert translation_prompts({"translation_prompts": saved}) == saved


def test_openai_daily_messages(monkeypatch):
    translator = make_translator(monkeypatch, OPENAI_PROFILE, target_language="en")
    prompt = translator._build_system_prompt("ja")
    assert translator._build_messages(prompt, "こんにちは") == [
        {"role": "system", "content": PROMPT_PRESETS["daily"].format(source_lang="Japanese", target_lang="English")},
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
    translator = make_translator(monkeypatch, HYMT_PROFILE, system_prompt=profile_prompt, target_language="zh")
    source = "こんにちは {source_text}"
    prompt = translator._build_system_prompt("ja")
    expected = HYMT_PROMPT.format(source_lang="Japanese", target_lang="Chinese") + "\n" + source
    assert prompt == expected.removesuffix("\n" + source)
    request = translator._build_request_kwargs(prompt, source)
    assert request["messages"] == [{"role": "user", "content": expected}]
    assert request["stream"] is False
    clone = translator.with_target_language("en")
    assert clone._build_messages(clone._build_system_prompt("ja"), source) == [
        {"role": "user", "content": HYMT_PROMPT.format(source_lang="Japanese", target_lang="English") + "\n" + source}
    ]


def test_hymt_custom_and_empty_prompt(monkeypatch):
    translator = make_translator(monkeypatch, HYMT_PROFILE, system_prompt="Custom {target_lang}", target_language="en")
    assert translator._build_messages(translator._build_system_prompt("ja"), "原文") == [
        {"role": "user", "content": "Custom English\n原文"}
    ]
    translator = make_translator(monkeypatch, HYMT_PROFILE, system_prompt="")
    assert translator._build_messages(translator._build_system_prompt("ja"), "原文") == [
        {"role": "user", "content": "原文"}
    ]


@pytest.mark.parametrize("model,profile", [(PLAMO_MODEL, PLAMO_PROFILE), (PLAMO_08B_MODEL, PLAMO_PROFILE), (PLAMO_8B_MODEL, PLAMO_PROFILE),
    *((model, HYMT_PROFILE) for model in (*HYMT_18B_MODELS, *HYMT_7B_MODELS))])
def test_local_profile_routing(model, profile):
    settings = {"translation_backend": LOCAL_BACKEND, LOCAL_BACKEND: {"model": model, "host": "0.0.0.0", "port": 8888}}
    active = local_model_config(settings)
    assert active["prompt_profile"] == profile
    assert "no_system_role" not in active
    assert active["model"] == model
    assert active["api_base"] == "http://127.0.0.1:8888/" + ("translate" if profile == PLAMO_PROFILE else "v1")
    command = server_command(settings)
    settings["translation_prompts"] = {profile: "custom"}
    assert server_command(settings) == command
    if profile == PLAMO_PROFILE:
        assert "--jinja" in command
