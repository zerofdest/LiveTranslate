from __future__ import annotations

from livetranslate.config.defaults import STARTUP_CONFIG, DEFAULT_TARGET_LANGUAGE, DEFAULT_SOURCE_LANGUAGE, API_MODEL_DEFAULTS, API_TIMEOUT, API_CONNECT_TIMEOUT, DIRECT_TRANSLATOR_THINKING_STYLE
import json
import logging
import os
import re
from decimal import Decimal

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import httpx

from livetranslate.translation.plamo.client import request_live_translation
from livetranslate.translation.local.config import EXTRA_TARGET_SLOTS
from livetranslate.translation.protocol import text_user_message, usage_counts
from livetranslate.translation.history import normalize_source
from livetranslate.config.ipc import managed_request

log = logging.getLogger("LiveTranslate.TL")

from livetranslate.translation.prompts import (
    OPENAI_PROFILE, PLAMO_PROFILE, HYMT_PROFILE, PROMPT_DEFAULTS, format_translation_prompt,
)


def _api_timeout(timeout):
    """Apply the same HTTP phase timeouts at construction and hot update."""
    import httpx

    return httpx.Timeout(timeout, connect=API_CONNECT_TIMEOUT)


def make_api_client(
    api_base: str, api_key: str, proxy: str = API_MODEL_DEFAULTS["proxy"], timeout=API_TIMEOUT
) -> httpx.Client:
    """One reusable client; HTTPX transport does not retry by default."""
    import httpx

    headers = httpx.Headers({
        "Authorization": "Bearer " + (api_key or STARTUP_CONFIG["translation"]["api_key"]),
        "Accept": "application/json",
    })
    for env, name in (("OPENAI_ORG_ID", "OpenAI-Organization"),
                      ("OPENAI_PROJECT_ID", "OpenAI-Project")):
        if (value := os.environ.get(env)):
            headers[name] = value
    for line in os.environ.get("OPENAI_CUSTOM_HEADERS", "").splitlines():
        name, sep, value = line.partition(":")
        if sep and name.strip():
            headers[name.strip()] = value.strip()

    kwargs = {
        "base_url": api_base,
        "headers": headers,
        "timeout": _api_timeout(timeout),
        "trust_env": proxy not in ("none", "", None),
        "follow_redirects": proxy == "system",
    }
    if proxy not in ("system", "none", "", None):
        kwargs["proxy"] = proxy
    return httpx.Client(**kwargs)


class APITranslationError(Exception):
    """Expected failure of an OpenAI-compatible HTTP request or response."""

    def __init__(self, message, *, usage=None):
        super().__init__(message)
        self.usage = usage


class APITranslationTimeout(APITranslationError):
    pass


class APITranslationConnectionError(APITranslationError):
    pass


class APITranslationStatusError(APITranslationError):
    def __init__(self, status_code, detail, *, usage=None):
        self.status_code = status_code
        super().__init__(f"HTTP {status_code}: {detail}", usage=usage)


class APITranslationResponseError(APITranslationError):
    pass


def request_chat_completion(client, payload, timeout):
    """Send one complete JSON request, return (text, prompt tokens, completion tokens)."""
    import httpx

    try:
        response = client.post("chat/completions", json=payload, timeout=_api_timeout(timeout))
        response.raise_for_status()
    except httpx.TimeoutException as exc:
        raise APITranslationTimeout(f"Request timed out: {exc}") from exc
    except httpx.HTTPStatusError as exc:
        response = exc.response
        detail = response.reason_phrase
        body = None
        try:
            body = response.json()
            error = body.get("error") if isinstance(body, dict) else None
            if isinstance(error, dict):
                error = error.get("message")
            if isinstance(error, str) and error.strip():
                detail = error.strip()
            elif isinstance(body, dict) and isinstance(body.get("message"), str):
                detail = body["message"]
        except ValueError:
            detail = response.text.strip() or detail
        # Error details also reach public captions. Some providers echo the
        # submitted credential in a rejection message.
        token = exc.request.headers.get("Authorization", "").partition(" ")[2]
        if token:
            detail = detail.replace(token, "[redacted]")
        usage = body.get("usage") if isinstance(body, dict) else None
        raise APITranslationStatusError(response.status_code, detail[:1200], usage=usage) from exc
    except httpx.RequestError as exc:
        raise APITranslationConnectionError(f"Connection/request failed: {exc}") from exc

    try:
        data = response.json()
    except (ValueError, UnicodeError) as exc:
        raise APITranslationResponseError(f"Invalid API response: {exc}") from exc
    return parse_chat_completion(data)


def parse_chat_completion(data):
    """Extract the text and usage shared by local and remote completions."""
    usage = data.get("usage") if isinstance(data, dict) else None
    try:
        if not isinstance(data, dict):
            raise ValueError("expected a JSON object")
        choices = data.get("choices")
        if not isinstance(choices, list) or not choices or not isinstance(choices[0], dict):
            raise ValueError("missing or empty choices")
        message = choices[0].get("message")
        if not isinstance(message, dict):
            raise ValueError("missing or invalid choices[0].message")
        content = message.get("content")
        if content is not None and not isinstance(content, str):
            raise ValueError("invalid message.content")
    except (ValueError, UnicodeError) as exc:
        raise APITranslationResponseError(f"Invalid API response: {exc}", usage=usage) from exc
    return (content or "").strip(), *usage_counts(usage)


def translation_extra_body(extra_body):
    """Reserve messages and complete-response mode for the translator."""
    return {k: v for k, v in dict(extra_body or {}).items()
            if k not in ("messages", "stream", "stream_options")}


def _per_token(price):
    """Convert a model's price per million once, before opening a client."""
    if type(price) not in (int, float) or not 0 <= price < float("inf"):
        raise ValueError("Token prices must be finite, non-negative numbers")
    return Decimal(str(price)) / 1_000_000


class ThinkingBudgetError(Exception):
    """Empty completion that still consumed completion tokens."""


_OVERRIDE_KEYS = (
    "temperature",
    "top_p",
    "max_tokens",
    "frequency_penalty",
    "presence_penalty",
    "seed",
)


# Per-provider request shapes that turn thinking/reasoning off. Thinking
# left ON silently burns the whole max_tokens budget on reasoning and the
# completion comes back empty (issue #38), which the UI then renders as
# untranslated same-language text.
#   deepseek: DeepSeek API, Volcano Ark, Zhipu GLM (nested thinking object)
#   qwen:     DashScope/Model Studio, SiliconFlow (flat enable_thinking)
#   vllm:     self-hosted vLLM/SGLang (chat template kwarg)
#   openai:   OpenAI GPT-5.1+/Grok 4.3+ (reasoning_effort=none)
#   minimal:  original OpenAI GPT-5/-mini/-nano, which cannot go below minimal
#   off:      send nothing (non-thinking models, LM Studio, Ollama /v1)
THINKING_STYLES = ("auto", "deepseek", "qwen", "vllm", "openai", "minimal", "off")

_NESTED_THINKING_MODELS = ("deepseek", "glm")
_NESTED_THINKING_ENDPOINTS = ("deepseek", "volces", "api.z.ai", "bigmodel")
_OPENAI_ENDPOINTS = ("api.openai.com", "openai.azure.com")
_PARAMLESS_ENDPOINTS = ("api.x.ai", "api.anthropic.com")
_OPENAI_MODEL_RE = re.compile(r"(?:^|/)(?:gpt-(\d+)(?:\.(\d+))?|o\d)")


def is_openai_endpoint(api_base) -> bool:
    endpoint = str(api_base or "").lower()
    return any(m in endpoint for m in _OPENAI_ENDPOINTS)


def _openai_reasoning_style(model_id: str) -> str:
    # Non-reasoning ids reject reasoning_effort, so only GPT-5+ reasoning models get one.
    m = _OPENAI_MODEL_RE.search(model_id)
    if not m or m.group(1) is None or "chat" in model_id:
        return "off"
    version = (int(m.group(1)), int(m.group(2) or 0))
    if version < (5, 0):
        return "off"
    return "minimal" if version == (5, 0) else "openai"


def _rejects_temperature(api_base, model, style) -> bool:
    if not is_openai_endpoint(api_base):
        return False
    m = _OPENAI_MODEL_RE.search(str(model or "").lower())
    return style == "minimal" or bool(m and m.group(1) is None)


def resolve_thinking_style(style, api_base, model) -> str:
    """Resolve a thinking_style setting to a concrete provider style.

    "auto" guesses from the endpoint/model id. Official OpenAI endpoints get
    reasoning_effort only for GPT-5+ reasoning ids; xAI/Anthropic get "off"
    because they reject unknown request parameters.
    """
    if style in THINKING_STYLES and style != "auto":
        return style
    endpoint = str(api_base or "").lower()
    model_id = str(model or "").lower()
    if any(m in model_id for m in _NESTED_THINKING_MODELS) or any(
        m in endpoint for m in _NESTED_THINKING_ENDPOINTS
    ):
        return "deepseek"
    if any(m in endpoint for m in _OPENAI_ENDPOINTS):
        return _openai_reasoning_style(model_id)
    if any(m in endpoint for m in _PARAMLESS_ENDPOINTS):
        return "off"
    return "qwen"


def thinking_disable_body(style: str) -> dict:
    """Request-body fragment that disables thinking for a concrete style."""
    if style == "deepseek":
        return {"thinking": {"type": "disabled"}}
    if style == "qwen":
        return {"enable_thinking": False}
    if style == "vllm":
        return {"chat_template_kwargs": {"enable_thinking": False}}
    if style == "openai":
        return {"reasoning_effort": "none"}
    if style == "minimal":
        return {"reasoning_effort": "minimal"}
    return {}


class Translator:
    """LLM-based translation using OpenAI-compatible API."""

    def __init__(
        self,
        api_base,
        api_key,
        model,
        target_language=DEFAULT_TARGET_LANGUAGE,
        max_tokens=STARTUP_CONFIG["translation"]["max_tokens"],
        temperature=STARTUP_CONFIG["translation"]["temperature"],
        system_prompt=None,
        proxy=API_MODEL_DEFAULTS["proxy"],
        json_response=API_MODEL_DEFAULTS["json_response"],
        timeout=API_TIMEOUT,
        overrides=None,
        extra_body=None,
        thinking_style=DIRECT_TRANSLATOR_THINKING_STYLE,
        prompt_profile=OPENAI_PROFILE,
        shared_source_history=False,
        input_price=API_MODEL_DEFAULTS["input_price"],
        output_price=API_MODEL_DEFAULTS["output_price"],
    ):
        self._input_rate = _per_token(input_price)
        self._output_rate = _per_token(output_price)
        self._client = (None if prompt_profile in (PLAMO_PROFILE, HYMT_PROFILE) else
                        make_api_client(api_base, api_key, proxy, timeout=timeout))
        self._owns_client = True
        self._timeout = timeout
        self._api_base = api_base or ""
        self._extra_target_slot = None
        self._thinking_style = resolve_thinking_style(
            thinking_style, api_base, model
        )
        self._json_response = json_response and prompt_profile != HYMT_PROFILE
        if self._thinking_style != "off":
            log.info(
                f"Translator: thinking disabled for {model} via "
                f"{self._thinking_style} style "
                f"({thinking_disable_body(self._thinking_style)})"
            )
        if self._json_response:
            log.info(f"Translator: json_response enabled for {model}")
        self._model = model
        self._target_language = target_language
        self._max_tokens = max_tokens
        self._temperature = temperature
        self._overrides = {k: v for k, v in (overrides or {}).items() if v is not None}
        self._extra_body = translation_extra_body(extra_body)
        if self._overrides:
            log.info(f"Translator overrides: {self._overrides}")
        if self._extra_body:
            log.info(f"Translator extra_body keys: {sorted(self._extra_body)}")
        self._prompt_profile = prompt_profile
        self._system_prompt_template = (
            PROMPT_DEFAULTS[prompt_profile] if system_prompt is None else system_prompt
        )
        self._context_turns = API_MODEL_DEFAULTS["context_turns"]
        self._shared_source_history = shared_source_history or prompt_profile in (PLAMO_PROFILE, HYMT_PROFILE)
        self._history = []  # API models only; local gateways own shared in-memory history
        self._last_usage = (0, 0)
        self._last_plamo_warnings = ()

    @property
    def last_plamo_warnings(self):
        """Display-only diagnostics from the last PLaMo request."""
        return self._last_plamo_warnings

    @property
    def last_usage(self):
        """Reported (prompt, completion) tokens for the last call, even on error."""
        return self._last_usage

    @property
    def last_cost(self):
        prompt, completion = self._last_usage
        return prompt * self._input_rate + completion * self._output_rate

    def set_target_language(self, target_language: str):
        self._target_language = target_language

    def set_timeout(self, timeout: int):
        self._timeout = timeout

    def close(self):
        """Close the owning client after all primary/extra requests finish."""
        if self._owns_client and self._client is not None:
            self._client.close()

    def set_context_turns(self, n: int):
        self._context_turns = n
        if self._context_turns == 0:
            self._history.clear()

    @property
    def uses_plamo_gateway(self):
        return self._prompt_profile == PLAMO_PROFILE

    @property
    def uses_shared_source_history(self):
        return self._shared_source_history

    def record_source(self, text, segment_id, *, replaces_segment_id=None):
        """Submit a FIFO history update and wait for its acknowledgement."""
        text = normalize_source(text)
        fields = {"segment_id": segment_id, "text": text}
        if replaces_segment_id is not None:
            fields["replaces_segment_id"] = replaces_segment_id
        for attempt in range(2):
            try:
                reply = managed_request("history_record", **fields)
                if reply.get("segment_id") != segment_id:
                    raise OSError("Invalid source history acknowledgement")
                return text
            except (OSError, ValueError):
                if attempt:
                    raise
        raise AssertionError("unreachable")

    def clear_shared_history(self):
        """Clear the managed store after draining the translation worker."""
        managed_request("history_clear")

    def clear_history(self):
        self._history.clear()

    @property
    def uses_local_gateway(self):
        return self._prompt_profile in (PLAMO_PROFILE, HYMT_PROFILE)

    def with_target_language(self, target_language: str) -> "Translator":
        """Create a new Translator with a different target language, sharing the same client."""
        t = Translator.__new__(Translator)
        t._client = self._client
        t._owns_client = False
        t._timeout = self._timeout
        t._api_base = self._api_base
        t._extra_target_slot = None
        if self.uses_local_gateway:
            t._extra_target_slot = EXTRA_TARGET_SLOTS.get(target_language)
            if t._extra_target_slot is None:
                raise ValueError(f"Invalid subtitle target language: {target_language}")
        t._thinking_style = self._thinking_style
        t._json_response = self._json_response
        t._model = self._model
        t._target_language = target_language
        t._max_tokens = self._max_tokens
        t._temperature = self._temperature
        t._overrides = dict(self._overrides)
        t._extra_body = dict(self._extra_body)
        t._prompt_profile = self._prompt_profile
        t._system_prompt_template = self._system_prompt_template
        t._shared_source_history = self._shared_source_history
        t._context_turns = self._context_turns if self.uses_shared_source_history else 0
        t._history = []
        t._input_rate = self._input_rate
        t._output_rate = self._output_rate
        t._last_usage = (0, 0)
        t._last_plamo_warnings = ()
        return t

    def _build_system_prompt(self, source_lang):
        try:
            prompt = format_translation_prompt(
                self._system_prompt_template, source_lang, self._target_language
            )
        except (KeyError, IndexError, ValueError) as e:
            log.warning(f"Bad prompt template, falling back to profile default: {e}")
            prompt = format_translation_prompt(
                PROMPT_DEFAULTS[self._prompt_profile], source_lang, self._target_language
            )
        if self._json_response:
            prompt += '\nRespond in JSON format: {"t": "translated text"}'
        return prompt

    def source_history_snapshot(self):
        """Return the recent in-memory sources for an API model."""
        if self._context_turns <= 0:
            return ()
        return tuple(text for _, text in self._history[-self._context_turns:])

    def _build_messages(self, system_prompt, text):
        history = [{"role": "user", "content": source}
                   for source in self.source_history_snapshot()]
        if history:
            text = (
                "Use previous user messages only as source-language context.\n"
                "Translate only the following source text:\n"
                f"{text}"
            )
        if system_prompt:
            text = f"{system_prompt}\n\n{text}"
        return [*history, text_user_message(text)]

    def remember_source(self, text, *, segment_id=None, replaces_segment_id=None):
        if self.uses_shared_source_history or self._context_turns <= 0 or not text:
            return
        record = (segment_id, text)
        if replaces_segment_id is not None and self._history and self._history[-1][0] == replaces_segment_id:
            self._history[-1] = record
            return
        self._history.append(record)
        max_keep = self._context_turns + 2
        if len(self._history) > max_keep:
            self._history = self._history[-self._context_turns:]

    def _build_request_kwargs(self, system_prompt, text, source_language=DEFAULT_SOURCE_LANGUAGE):
        if self.uses_local_gateway:
            raise RuntimeError("Local translation requests are built by the gateway client")
        kwargs = dict(
            model=self._model,
            max_tokens=self._max_tokens,
            temperature=self._temperature,
            stream=False,
        )
        kwargs["messages"] = self._build_messages(system_prompt, text)
        if _rejects_temperature(self._api_base, self._model, self._thinking_style):
            del kwargs["temperature"]
        for k in _OVERRIDE_KEYS:
            if k in self._overrides:
                kwargs[k] = self._overrides[k]
        if is_openai_endpoint(self._api_base):
            kwargs["max_completion_tokens"] = kwargs.pop("max_tokens")
        extra_body = thinking_disable_body(self._thinking_style)
        if self._extra_body:
            extra_body.update(self._extra_body)
        if self._json_response:
            kwargs["response_format"] = {
                "type": "json_schema",
                "json_schema": {
                    "name": "translation",
                    "strict": True,
                    "schema": {
                        "type": "object",
                        "properties": {"t": {"type": "string"}},
                        "required": ["t"],
                        "additionalProperties": False,
                    },
                },
            }
        kwargs.update(extra_body)
        return kwargs

    def translate(self, text: str, source_language: str | None = None, *, remember=True):
        """Return one complete translation for one ASR segment."""
        self._last_usage = (0, 0)
        self._last_plamo_warnings = ()
        try:
            if self.uses_local_gateway:
                if not self._api_base:
                    raise RuntimeError("Start LiveTranslate through its launcher to use the local translation gateway")
                response = request_live_translation(
                    self._api_base, text, self._timeout, extra_slot=self._extra_target_slot,
                    source_language=source_language)
                result, prompt, completion = parse_chat_completion(response)
                warnings = response.get("warnings", [])
                if isinstance(warnings, list):
                    self._last_plamo_warnings = tuple(w for w in warnings if isinstance(w, str) and w)
            else:
                source_language = "en" if source_language is None else source_language
                system_prompt = self._build_system_prompt(source_language)
                result, prompt, completion = self._translate_sync(system_prompt, text, source_language)
        except Exception as exc:
            # A failed gateway retry can still report usage from earlier attempts.
            self._last_usage = usage_counts(getattr(exc, "usage", None))
            raise
        # Save usage before validating the generated text. Malformed structured
        # output and empty reasoning completions may still be billable.
        self._last_usage = (prompt, completion)
        if self._json_response and not self.uses_local_gateway:
            result = self._extract_json_translation(result)
        if not self.uses_plamo_gateway:
            self._warn_if_thinking_burned(result)
        if remember and result and not self.uses_local_gateway:
            self.remember_source(text)
        return result

    def _extract_json_translation(self, raw: str) -> str:
        """Extract translation from JSON response, fallback to raw text."""
        try:
            data = json.loads(raw)
            if isinstance(data, dict) and "t" in data:
                if not isinstance(data["t"], str):
                    raise APITranslationResponseError("Invalid JSON translation: t must be a string")
                return data["t"]
        except (json.JSONDecodeError, TypeError):
            pass
        return raw

    def _warn_if_thinking_burned(self, result: str):
        """Diagnose empty completions caused by an unclosed thinking mode."""
        completion = self._last_usage[1]
        if result or completion <= 0:
            return
        log.warning(
            f"Empty translation but {completion} completion "
            "tokens were used - the model likely spent the whole max_tokens "
            "budget on reasoning; pick the correct thinking style for this "
            f"provider in the model edit dialog (current: {self._thinking_style})"
        )
        raise ThinkingBudgetError(
            f"empty completion, check thinking_style ({self._thinking_style})"
        )

    def _translate_sync(self, system_prompt, text, source_language=DEFAULT_SOURCE_LANGUAGE):
        kwargs = self._build_request_kwargs(system_prompt, text, source_language=source_language)
        return request_chat_completion(self._client, kwargs, self._timeout)
