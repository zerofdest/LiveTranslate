import json
import logging
import re

import httpx
from openai import OpenAI

from plamo_bridge import request_google, record_source

log = logging.getLogger("LiveTranslate.TL")

LANGUAGE_DISPLAY = {
    "en": "English",
    "ja": "Japanese",
    "zh": "Chinese",
    "ko": "Korean",
    "fr": "French",
    "de": "German",
    "es": "Spanish",
    "ru": "Russian",
    "pt": "Portuguese",
    "it": "Italian",
    "nl": "Dutch",
    "pl": "Polish",
    "tr": "Turkish",
    "ar": "Arabic",
    "th": "Thai",
    "vi": "Vietnamese",
    "id": "Indonesian",
    "ms": "Malay",
    "hi": "Hindi",
    "uk": "Ukrainian",
    "cs": "Czech",
    "ro": "Romanian",
    "el": "Greek",
    "hu": "Hungarian",
    "sv": "Swedish",
    "da": "Danish",
    "fi": "Finnish",
    "no": "Norwegian",
    "he": "Hebrew",
}

DEFAULT_PROMPT = (
    "You are a real-time subtitle translator. Translate {source_lang} into {target_lang}.\n"
    "Rules:\n"
    "- Output ONLY one single best translation, nothing else.\n"
    "- Never include alternatives, parenthetical options, annotations, or explanations.\n"
    "- Keep proper nouns, names, and brand names untranslated.\n"
    "- Translate repeated expressions concisely, not mechanically word-for-word.\n"
    "- Keep subtitles fluent and natural; avoid overly literal or stiff phrasing.\n"
    "- Auto-correct likely ASR errors based on context and common sense."
)

PROMPT_PRESETS = {
    "daily": (
        "You are a real-time subtitle translator for casual conversation. "
        "Translate {source_lang} into {target_lang}.\n"
        "Rules:\n"
        "- Output ONLY one single best translation, nothing else.\n"
        "- Never include alternatives, parenthetical options, annotations, or explanations.\n"
        "- Keep proper nouns, names, and brand names untranslated.\n"
        "- Use natural, casual, everyday language. Keep it conversational and concise.\n"
        "- Auto-correct likely ASR errors based on context and common sense."
    ),
    "esports": (
        "You are a real-time subtitle translator for esports/gaming live streams. "
        "Translate {source_lang} into {target_lang}.\n"
        "Rules:\n"
        "- Output ONLY one single best translation, nothing else.\n"
        "- Never include alternatives, parenthetical options, annotations, or explanations.\n"
        "- Keep player names (IGN), team names, game terms, and brand names untranslated.\n"
        "- Use energetic, concise language appropriate for competitive gaming commentary.\n"
        "- Auto-correct likely ASR errors based on context and common sense."
    ),
    "anime": (
        "You are a real-time subtitle translator for anime, movies, and TV shows. "
        "Translate {source_lang} into {target_lang}.\n"
        "Rules:\n"
        "- Output ONLY one single best translation, nothing else.\n"
        "- Never include alternatives, parenthetical options, annotations, or explanations.\n"
        "- Keep character names, place names, and cultural terms untranslated.\n"
        "- Use natural, expressive language that matches the tone and emotion of the dialogue.\n"
        "- Auto-correct likely ASR errors based on context and common sense."
    ),
    "webid": (
        "You are a real-time subtitle translator for an online identity-verification "
        "(WebID / video KYC) call. Translate {source_lang} into {target_lang}.\n"
        "Rules:\n"
        "- Output ONLY one single best translation, nothing else.\n"
        "- Never include alternatives, parenthetical options, annotations, or explanations.\n"
        "- Context: a verification agent and a customer on a video call inspect ID documents "
        "(passport, ID card). Words about reading or seeing refer to the document or the camera "
        "image, NOT literacy — e.g. 'I can't read it' means the text/photo is unclear, not that "
        "the person is illiterate.\n"
        "- Render camera/document instructions naturally (hold it up, tilt it, move closer, "
        "lighting, focus, read the number aloud, turn it over).\n"
        "- Keep names, document numbers, and verification codes exactly as spoken.\n"
        "- Auto-correct likely ASR errors based on this verification context."
    ),
}


OPENAI_PROFILE = "openai_compatible"
PLAMO_PROFILE = "plamo3"
HYMT_PROFILE = "hymt3"
HYMT_PROMPT = (
    "Translate the following text from {source_lang} into {target_lang}. Note that you should only "
    "output the translated result without any additional explanation:"
)
# Migrate only the previous built-in default, not user-customized templates.
_LEGACY_HYMT_PROMPT = (
    "Translate the following text into {target_lang}. Note that you should only "
    "output the translated result without any additional explanation:\n{source_text}"
)
PROMPT_DEFAULTS = {
    OPENAI_PROFILE: PROMPT_PRESETS["daily"],
    PLAMO_PROFILE: "",
    HYMT_PROFILE: HYMT_PROMPT,
}


def translation_prompts(settings):
    """Load independent templates; migrate the old shared value to the API only."""
    saved = settings.get("translation_prompts") or {}
    result = dict(PROMPT_DEFAULTS)
    legacy = settings.get("system_prompt")
    if isinstance(legacy, str) and legacy.strip() and legacy.strip() != DEFAULT_PROMPT.strip():
        result[OPENAI_PROFILE] = legacy
    for profile in result:
        if isinstance(saved.get(profile), str):
            result[profile] = saved[profile]
    if result[HYMT_PROFILE] == _LEGACY_HYMT_PROMPT:
        result[HYMT_PROFILE] = HYMT_PROMPT
    return result


def make_openai_client(
    api_base: str, api_key: str, proxy: str = "none", timeout=None, max_retries=0
) -> OpenAI:
    # openai 3.x rejects an empty key; keyless servers (Ollama, llama.cpp) accept any value
    # SDK retries would multiply the timeout; a late subtitle is useless, the next sentence retries
    kwargs = {"base_url": api_base, "api_key": api_key or "none", "max_retries": max_retries}
    if timeout is not None:
        kwargs["timeout"] = httpx.Timeout(timeout, connect=5.0)
    if proxy == "system":
        pass
    elif proxy in ("none", "", None):
        kwargs["http_client"] = httpx.Client(trust_env=False)
    else:
        kwargs["http_client"] = httpx.Client(proxy=proxy)
    return OpenAI(**kwargs)


def translation_extra_body(extra_body):
    """Keep advanced API options, excluding removed incremental-output options."""
    return {k: v for k, v in dict(extra_body or {}).items() if k not in ("stream", "stream_options")}


class RepetitionError(Exception):
    """Raised when model output contains repetition loops."""
    pass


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
        target_language="zh",
        max_tokens=256,
        temperature=0.3,
        system_prompt=None,
        proxy="none",
        no_system_role=False,
        no_think=False,
        json_response=False,
        timeout=10,
        overrides=None,
        extra_body=None,
        thinking_style=None,
        prompt_profile=OPENAI_PROFILE,
    ):
        self._client = (None if prompt_profile == PLAMO_PROFILE else
                        make_openai_client(api_base, api_key, proxy, timeout=timeout))
        self._timeout = timeout
        self._api_base = api_base or ""
        self._no_system_role = prompt_profile == OPENAI_PROFILE and no_system_role
        if thinking_style is None:
            # Legacy configs only carry the no_think bool
            thinking_style = "auto" if no_think else "off"
        self._thinking_style = resolve_thinking_style(
            thinking_style, api_base, model
        )
        self._json_response = json_response
        if self._thinking_style != "off":
            log.info(
                f"Translator: thinking disabled for {model} via "
                f"{self._thinking_style} style "
                f"({thinking_disable_body(self._thinking_style)})"
            )
        if json_response:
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
        self._context_turns = 0
        self._history = []  # list of raw ASR source texts only
        self._last_prompt_tokens = 0
        self._last_completion_tokens = 0
        self._last_plamo_warnings = ()

    @property
    def last_plamo_warnings(self):
        """Display-only diagnostics from the last PLaMo request."""
        return self._last_plamo_warnings

    @property
    def last_usage(self):
        """(prompt_tokens, completion_tokens) from last translate call."""
        return self._last_prompt_tokens, self._last_completion_tokens

    def set_target_language(self, target_language: str):
        self._target_language = target_language

    def set_timeout(self, timeout: int):
        self._timeout = timeout
        if self._client is not None:
            self._client = self._client.copy(timeout=timeout)

    def set_context_turns(self, n: int):
        # Hy-MT3 uses its existing single-message, no-history format.
        self._context_turns = n if self._prompt_profile != HYMT_PROFILE else 0
        if self._context_turns == 0:
            self._history.clear()

    @property
    def uses_plamo_gateway(self):
        return self._prompt_profile == PLAMO_PROFILE

    def record_plamo_source(self, text):
        """Record once per accepted ASR segment, not once per target language."""
        return record_source(text, self._context_turns)

    def clear_history(self):
        self._history.clear()

    def with_target_language(self, target_language: str) -> "Translator":
        """Create a new Translator with a different target language, sharing the same client."""
        t = Translator.__new__(Translator)
        t._client = self._client
        t._timeout = self._timeout
        t._api_base = self._api_base
        t._no_system_role = self._no_system_role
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
        t._context_turns = 0
        t._history = []
        t._last_prompt_tokens = 0
        t._last_completion_tokens = 0
        t._last_plamo_warnings = ()
        return t

    def _build_system_prompt(self, source_lang):
        src = LANGUAGE_DISPLAY.get(source_lang, source_lang)
        tgt = LANGUAGE_DISPLAY.get(self._target_language, self._target_language)
        values = dict(source_lang=src, target_lang=tgt)
        try:
            prompt = self._system_prompt_template.format(**values)
        except (KeyError, IndexError, ValueError) as e:
            log.warning(f"Bad prompt template, falling back to profile default: {e}")
            prompt = PROMPT_DEFAULTS[self._prompt_profile].format(**values)
        if self._json_response:
            prompt += '\nRespond in JSON format: {"t": "translated text"}'
        return prompt

    def _recent_source_context(self):
        if self._context_turns <= 0:
            return ""
        return "\n".join(self._history[-self._context_turns:])

    def _build_messages(self, system_prompt, text):
        # Hy-MT3 intentionally does not use History or the API-only role flag.
        if self._prompt_profile == HYMT_PROFILE:
            content = f"{system_prompt}\n{text}" if system_prompt else text
            return [{"role": "user", "content": content}]

        if self._prompt_profile == OPENAI_PROFILE:
            context = self._recent_source_context()
            if context:
                text = (
                    "Previous ASR text (reference only; do not translate):\n"
                    f"{context}\n\n"
                    "Current ASR text (translate only this):\n"
                    f"{text}"
                )
            if self._no_system_role:
                content = f"{system_prompt}\n{text}" if system_prompt else text
                return [{"role": "user", "content": content}]

        msgs = [{"role": "system", "content": system_prompt}] if system_prompt else []
        msgs.append({"role": "user", "content": text})
        return msgs

    def _append_history(self, text):
        if self._prompt_profile == OPENAI_PROFILE and self._context_turns > 0 and text:
            self._history.append(text)
            max_keep = self._context_turns + 2
            if len(self._history) > max_keep:
                self._history = self._history[-self._context_turns:]

    def _build_request_kwargs(self, system_prompt, text, source_language="auto"):
        if self.uses_plamo_gateway:
            raise RuntimeError("PLaMo uses the local Google-style gateway, not chat completions")
        kwargs = dict(
            model=self._model,
            messages=self._build_messages(system_prompt, text),
            max_tokens=self._max_tokens,
            temperature=self._temperature,
            stream=False,
        )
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
        if extra_body:
            kwargs["extra_body"] = extra_body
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
        return kwargs

    def translate(self, text: str, source_language: str = "en"):
        """Return one complete translation for one ASR segment."""
        self._last_plamo_warnings = ()
        if self.uses_plamo_gateway:
            response = request_google(self._api_base, text, source_language,
                                      self._target_language, self._timeout)
            warnings = response.get("warnings", [])
            if isinstance(warnings, list):
                self._last_plamo_warnings = tuple(w for w in warnings if isinstance(w, str) and w)
            usage = response.get("usage") or {}
            self._last_prompt_tokens = usage.get("prompt_tokens") or 0
            self._last_completion_tokens = usage.get("completion_tokens") or 0
            result = "".join(sentence["trans"] for sentence in response["sentences"]).strip()
        else:
            system_prompt = self._build_system_prompt(source_language)
            result = self._translate_sync(system_prompt, text, source_language)
        if self._check_repetition(result):
            raise RepetitionError(result)
        if result and not self.uses_plamo_gateway:
            self._append_history(text)
        return result

    def _extract_json_translation(self, raw: str) -> str:
        """Extract translation from JSON response, fallback to raw text."""
        try:
            data = json.loads(raw)
            if isinstance(data, dict) and "t" in data:
                return data["t"]
        except (json.JSONDecodeError, TypeError):
            pass
        return raw

    def _warn_if_thinking_burned(self, result: str):
        """Diagnose empty completions caused by an unclosed thinking mode."""
        if result or self._last_completion_tokens <= 0:
            return
        log.warning(
            f"Empty translation but {self._last_completion_tokens} completion "
            "tokens were used - the model likely spent the whole max_tokens "
            "budget on reasoning; pick the correct thinking style for this "
            f"provider in the model edit dialog (current: {self._thinking_style})"
        )
        raise ThinkingBudgetError(
            f"empty completion, check thinking_style ({self._thinking_style})"
        )

    @staticmethod
    def _check_repetition(text: str) -> bool:
        """Detect repetition loops in model output."""
        if not text or len(text) < 40:
            return False
        for plen in range(8, len(text) // 2 + 1):
            if text[plen:plen * 2] == text[:plen]:
                return True
        return False

    def _translate_sync(self, system_prompt, text, source_language="auto"):
        kwargs = self._build_request_kwargs(system_prompt, text, source_language=source_language)
        resp = self._client.chat.completions.create(**kwargs)
        self._last_prompt_tokens = 0
        self._last_completion_tokens = 0
        if resp.usage:
            self._last_prompt_tokens = resp.usage.prompt_tokens or 0
            self._last_completion_tokens = resp.usage.completion_tokens or 0
        result = (resp.choices[0].message.content or "").strip()
        if self._json_response:
            result = self._extract_json_translation(result)
        self._warn_if_thinking_burned(result)
        return result
