"""Offline checks and construction shared by setup, startup and live edits."""
import json
import logging
import math
from urllib.parse import urlsplit

from livetranslate.config.defaults import API_MODEL_DEFAULTS, API_TIMEOUT, OPENAI_PROFILE, THINKING_STYLES
from livetranslate.config.languages import target_language_selection
from livetranslate.i18n import t
from livetranslate.assets import MODEL_ASSETS
from livetranslate.translation.history import MAX_CONTEXT_TURNS
from livetranslate.translation.prompts import translation_prompts
from livetranslate.translation.protocol import RESERVED_CHAT_FIELDS

log = logging.getLogger("LiveTranslate.Settings")
_INT_MAX = 2**31 - 1


def _url(value, *, proxy=False):
    # HTTPX accepts relative URLs and normalizes whitespace. Reject those here,
    # before an invalid base can be persisted. Never echo proxy credentials.
    try:
        parts = urlsplit(value)
        allowed = ("http", "https", "socks5", "socks5h") if proxy else ("http", "https")
        if (not isinstance(value, str) or parts.scheme not in allowed or not parts.hostname
                or parts.port == 0 or parts.netloc.endswith(":") or parts.fragment
                or any(ord(c) < 33 or ord(c) == 127 or c.isspace() or c == "\\" for c in value)
                or (proxy and (parts.path not in ("", "/") or parts.query))
                or (not proxy and (parts.username is not None or parts.query))):
            raise ValueError
    except (ValueError, TypeError, AttributeError):
        raise ValueError(t("invalid_proxy" if proxy else "invalid_api_base")) from None
    if parts.scheme in ("socks5", "socks5h"):
        try:
            import socksio  # noqa: F401 - optional HTTPX transport
        except ImportError:
            raise ValueError(t("missing_socks")) from None


def _number(data, key, low, high, *, integer=False, optional=False):
    if key not in data or (optional and data[key] is None):
        return
    value = data[key]
    if (type(value) not in (int, float) or (integer and type(value) is not int)
            or not low <= value <= high or not math.isfinite(value)):
        raise ValueError(f"Invalid {key}")


def validate_api(model):
    if (any(not isinstance(model.get(key), str) for key in ("name", "model", "api_key", "api_base"))
            or not model["name"].strip() or not model["model"].strip()):
        raise ValueError("Incomplete translation model configuration")
    _url(model["api_base"])
    proxy = model.get("proxy", API_MODEL_DEFAULTS["proxy"])
    if proxy not in ("system", "none", "", None):
        _url(proxy, proxy=True)
    if any(ord(c) < 32 or ord(c) > 126 for c in model["api_key"]):
        raise ValueError("Invalid API key format")
    _number(model, "context_turns", 0, MAX_CONTEXT_TURNS, integer=True)
    for key in ("input_price", "output_price"):
        _number(model, key, 0, float("inf"))
    if type(model.get("json_response", False)) is not bool:
        raise ValueError("Invalid json_response")
    if model.get("thinking_style", "auto") not in THINKING_STYLES:
        raise ValueError("Invalid thinking_style")
    if model.get("prompt_profile", OPENAI_PROFILE) != OPENAI_PROFILE:
        raise ValueError("Invalid API prompt profile")
    for key in ("overrides", "extra_body"):
        if model.get(key) is not None and not isinstance(model[key], dict):
            raise ValueError(f"Invalid {key}")
    extra = model.get("extra_body") or {}
    if not RESERVED_CHAT_FIELDS.isdisjoint(extra):
        raise ValueError("Reserved field in extra_body")
    json.dumps(extra, allow_nan=False)
    overrides = model.get("overrides") or {}
    for key, low, high in (("temperature", 0, 2), ("top_p", 0, 1),
                           ("frequency_penalty", -2, 2), ("presence_penalty", -2, 2)):
        _number(overrides, key, low, high, optional=True)
    _number(overrides, "max_tokens", 1, _INT_MAX, integer=True, optional=True)
    _number(overrides, "seed", 0, _INT_MAX, integer=True, optional=True)


def validate_local(local):
    if "model" in local and local["model"] not in MODEL_ASSETS:
        raise ValueError("Invalid local translation model")
    for key in ("llama_path", "model_path", "glossary_path"):
        if not isinstance(local.get(key, ""), str) or "\0" in local.get(key, ""):
            raise ValueError(f"Invalid {key}")
    for key, low, high in (("port", 1, 65535), ("context_turns", 0, MAX_CONTEXT_TURNS), ("ctx_size", 0, _INT_MAX),
                           ("n_predict", -2, _INT_MAX), ("parallel", -1, _INT_MAX), ("cache_ram", -1, _INT_MAX)):
        _number(local, key, low, high, integer=True)
    if type(local.get("max_translate_time_enabled", False)) is not bool:
        raise ValueError("Invalid max_translate_time_enabled")
    times = local.get("max_translate_time_by_model", {})
    if not isinstance(times, dict) or any(model not in MODEL_ASSETS for model in times):
        raise ValueError("Invalid max_translate_time_by_model")
    for ms in times.values():
        _number({"max_translate_time": ms}, "max_translate_time", 1, _INT_MAX, integer=True, optional=True)
    groups = local.get("model_options", {})
    if not isinstance(groups, dict):
        raise ValueError("Invalid model_options")
    for options in groups.values():
        if not isinstance(options, dict) or type(options.get("no_prefill_assistant", False)) is not bool:
            raise ValueError("Invalid model_options")
        _number(options, "temperature", 0, 100)
        _number(options, "top_k", -1, _INT_MAX, integer=True, optional=True)
        for key in ("top_p", "min_p", "repeat_penalty"):
            _number(options, key, 0, 100 if key == "repeat_penalty" else 1, optional=True)


def close_translator(client):
    if client is not None:
        try:
            client.close()
        except Exception as exc:
            log.warning("Translation client cleanup failed (%s)", type(exc).__name__)


def prepare_translator(config, settings, model, factory=None):
    """Construct exactly the object to install. No HTTP requests are made."""
    profile = model.get("prompt_profile", OPENAI_PROFILE)
    if profile == OPENAI_PROFILE or settings.get("translation_backend") == OPENAI_PROFILE:
        validate_api(model)
    defaults = config["translation"]
    target = target_language_selection(settings.get("target_language", defaults["target_language"]), model)
    client = None
    try:
        if factory is None:
            from livetranslate.translation.translator import Translator
            factory = Translator
        options = {key: model.get(key, API_MODEL_DEFAULTS[key]) for key in (
            "proxy", "thinking_style", "json_response", "input_price", "output_price")}
        client = factory(
            api_base=model["api_base"], api_key=model["api_key"], model=model["model"],
            target_language=target, max_tokens=defaults["max_tokens"], temperature=defaults["temperature"],
            system_prompt=translation_prompts(settings)[profile], prompt_profile=profile,
            timeout=settings.get("timeout", API_TIMEOUT), overrides=model.get("overrides"),
            extra_body=model.get("extra_body"),
            **options,
        )
        client.set_context_turns(model.get("context_turns", API_MODEL_DEFAULTS["context_turns"]))
        return client
    except Exception as exc:
        close_translator(client)
        # HTTPX exception messages can include the full proxy or API key.
        raise ValueError(f"{t('client_prepare_failed')} ({type(exc).__name__})") from None
