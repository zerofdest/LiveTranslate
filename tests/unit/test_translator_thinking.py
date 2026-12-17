import pytest

import livetranslate.translation.translator as translator_module

from livetranslate.translation.translator import ThinkingBudgetError, Translator, resolve_thinking_style, thinking_disable_body


class _DummyClient:
    pass


def _make_translator(monkeypatch, api_base, model, **kwargs):
    monkeypatch.setattr(
        translator_module,
        "make_openai_client",
        lambda *args, **client_kwargs: _DummyClient(),
    )
    kwargs.setdefault("no_think", True)
    return Translator(
        api_base=api_base,
        api_key="test-key",
        model=model,
        **kwargs,
    )


def _extra_body(translator):
    return translator._build_request_kwargs("system", "hello").get("extra_body")


# ── auto style detection ──


def test_deepseek_model_uses_nested_thinking_toggle(monkeypatch):
    translator = _make_translator(
        monkeypatch, "https://example.com/v1", "deepseek-v4-pro"
    )

    assert _extra_body(translator) == {"thinking": {"type": "disabled"}}


def test_official_deepseek_endpoint_supports_model_aliases(monkeypatch):
    translator = _make_translator(
        monkeypatch, "https://api.deepseek.com/v1", "production-alias"
    )

    assert _extra_body(translator) == {"thinking": {"type": "disabled"}}


def test_deepseek_proxy_endpoint_uses_nested_thinking_toggle(monkeypatch):
    translator = _make_translator(
        monkeypatch, "https://deepseek.gateway.example.com/v1", "production-alias"
    )

    assert _extra_body(translator) == {"thinking": {"type": "disabled"}}


def test_volcano_ark_endpoint_uses_nested_thinking_toggle(monkeypatch):
    translator = _make_translator(
        monkeypatch, "https://ark.cn-beijing.volces.com/api/v3", "ep-2026-alias"
    )

    assert _extra_body(translator) == {"thinking": {"type": "disabled"}}


def test_glm_model_uses_nested_thinking_toggle(monkeypatch):
    translator = _make_translator(monkeypatch, "https://example.com/v1", "glm-4.6")

    assert _extra_body(translator) == {"thinking": {"type": "disabled"}}


def test_non_deepseek_models_keep_legacy_toggle(monkeypatch):
    translator = _make_translator(monkeypatch, "https://example.com/v1", "qwen3")

    assert _extra_body(translator) == {"enable_thinking": False}


def test_official_openai_endpoint_sends_no_thinking_param_to_non_reasoning_models(monkeypatch):
    translator = _make_translator(
        monkeypatch, "https://api.openai.com/v1", "gpt-4.1"
    )

    assert _extra_body(translator) is None


# ── explicit styles ──


def test_explicit_vllm_style_uses_chat_template_kwargs(monkeypatch):
    translator = _make_translator(
        monkeypatch,
        "https://example.com/v1",
        "deepseek-r1-distill",
        thinking_style="vllm",
    )

    assert _extra_body(translator) == {
        "chat_template_kwargs": {"enable_thinking": False}
    }


def test_explicit_openai_style_uses_reasoning_effort(monkeypatch):
    translator = _make_translator(
        monkeypatch, "https://example.com/v1", "grok-4.3", thinking_style="openai"
    )

    assert _extra_body(translator) == {"reasoning_effort": "none"}


def test_explicit_off_style_sends_nothing(monkeypatch):
    translator = _make_translator(
        monkeypatch, "https://example.com/v1", "deepseek-v4", thinking_style="off"
    )

    assert _extra_body(translator) is None


def test_explicit_deepseek_style_overrides_detection(monkeypatch):
    translator = _make_translator(
        monkeypatch, "https://example.com/v1", "ep-custom", thinking_style="deepseek"
    )

    assert _extra_body(translator) == {"thinking": {"type": "disabled"}}


# ── legacy no_think migration ──


def test_legacy_no_think_false_sends_nothing(monkeypatch):
    translator = _make_translator(
        monkeypatch, "https://api.deepseek.com/v1", "deepseek-v4", no_think=False
    )

    assert _extra_body(translator) is None


# ── interaction with explicit extra_body ──


def test_explicit_extra_body_overrides_automatic_toggle(monkeypatch):
    translator = _make_translator(
        monkeypatch,
        "https://api.deepseek.com",
        "deepseek-v4-pro",
        extra_body={"thinking": {"type": "enabled"}, "user_id": "test"},
    )

    assert _extra_body(translator) == {
        "thinking": {"type": "enabled"},
        "user_id": "test",
    }


def test_target_language_clone_preserves_thinking_control(monkeypatch):
    translator = _make_translator(
        monkeypatch, "https://api.deepseek.com", "deepseek-v4-pro"
    )

    clone = translator.with_target_language("ja")

    assert _extra_body(clone) == {"thinking": {"type": "disabled"}}


# ── helpers ──


def test_resolve_thinking_style_passthrough():
    assert resolve_thinking_style("vllm", "https://api.deepseek.com", "x") == "vllm"
    assert resolve_thinking_style("off", "https://api.deepseek.com", "x") == "off"


def test_thinking_disable_body_returns_fresh_dicts():
    first = thinking_disable_body("deepseek")
    first["thinking"]["type"] = "mutated"

    assert thinking_disable_body("deepseek") == {"thinking": {"type": "disabled"}}


class _Usage:
    def __init__(self, prompt_tokens, completion_tokens):
        self.prompt_tokens = prompt_tokens
        self.completion_tokens = completion_tokens


class _Resp:
    def __init__(self, content, completion_tokens):
        self.usage = _Usage(3, completion_tokens)
        message = type("Message", (), {"content": content})()
        self.choices = [type("Choice", (), {"message": message})()]


class _SyncClient:
    def __init__(self, response):
        self._response = response
        self.chat = self
        self.completions = self

    def create(self, **kwargs):
        return self._response


def test_empty_completion_with_tokens_names_thinking_style(monkeypatch):
    translator = _make_translator(
        monkeypatch,
        "https://user:sk-SECRET@api.example.com/v1",
        "deepseek-v4",
        thinking_style="qwen",
    )
    translator._client = _SyncClient(_Resp("", 48))

    with pytest.raises(ThinkingBudgetError) as caught:
        translator.translate("hello")

    message = str(caught.value)
    assert message == "empty completion, check thinking_style (qwen)"
    assert "thinking_style" in message
    assert "qwen" in message
    assert "sk-SECRET" not in message


def test_empty_completion_without_tokens_stays_empty(monkeypatch):
    translator = _make_translator(
        monkeypatch, "https://api.example.com/v1", "qwen3"
    )
    translator._client = _SyncClient(_Resp("", 0))

    assert translator.translate("hello") == ""


@pytest.mark.parametrize(
    "model,style",
    [
        ("gpt-5.1", "openai"),
        ("gpt-5.4-mini", "openai"),
        ("gpt-6.1-sol", "openai"),
        ("gpt-5", "minimal"),
        ("gpt-5-nano", "minimal"),
        ("gpt-5-chat-latest", "off"),
        ("gpt-4.1", "off"),
        ("gpt-4o-mini", "off"),
        ("o3-mini", "off"),
    ],
)
def test_official_openai_reasoning_style_follows_model(model, style):
    assert resolve_thinking_style("auto", "https://api.openai.com/v1", model) == style


def test_openai_endpoint_uses_max_completion_tokens(monkeypatch):
    t = _make_translator(monkeypatch, "https://api.openai.com/v1", "gpt-5.2")
    kw = t._build_request_kwargs("system", "hello")
    assert "max_tokens" not in kw and kw["max_completion_tokens"] == 256
    assert kw["extra_body"] == {"reasoning_effort": "none"}
    assert kw["temperature"] == 0.3


def test_openai_override_max_tokens_is_renamed(monkeypatch):
    t = _make_translator(monkeypatch, "https://api.openai.com/v1", "gpt-4.1", overrides={"max_tokens": 99})
    kw = t._build_request_kwargs("system", "hello")
    assert kw["max_completion_tokens"] == 99 and "max_tokens" not in kw


def test_original_gpt5_and_o_series_drop_temperature(monkeypatch):
    for model in ("gpt-5-mini", "o4-mini"):
        kw = _make_translator(monkeypatch, "https://api.openai.com/v1", model)._build_request_kwargs("s", "h")
        assert "temperature" not in kw
    kw = _make_translator(
        monkeypatch, "https://api.openai.com/v1", "gpt-5", overrides={"temperature": 1.0}
    )._build_request_kwargs("s", "h")
    assert kw["temperature"] == 1.0


def test_other_endpoints_keep_max_tokens(monkeypatch):
    kw = _make_translator(monkeypatch, "https://api.deepseek.com", "deepseek-flash")._build_request_kwargs("s", "h")
    assert kw["max_tokens"] == 256 and "max_completion_tokens" not in kw
    assert kw["extra_body"] == {"thinking": {"type": "disabled"}}


def test_empty_api_key_still_builds_a_client():
    from livetranslate.translation.translator import make_openai_client

    client = make_openai_client("http://127.0.0.1:9/v1", "", "none")
    assert client.api_key == "none"
    client.close()
