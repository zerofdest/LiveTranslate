"""Shared settings for the llama.cpp panel and startup command."""

import os

from livetranslate.assets import MODEL_ASSETS, PLAMO_MODELS, HYMT_18B_MODELS, HYMT_7B_MODELS
from livetranslate.config.defaults import (
    HY_MT_OPTIONS, HYMT_PROFILE,
    LOCAL_HOST, LOCAL_TRANSLATION_DEFAULTS, PLAMO_OPTIONS, PLAMO_PROFILE, SERVER_DEFAULTS, USER_DEFAULTS,
)
from livetranslate.config.languages import TARGET_LANGUAGES
from livetranslate.paths import LLAMA_DIR, MODEL_DIR, resolve_user_path
from livetranslate.translation.protocol import CHAT_COMPLETIONS_PATH

LOCAL_BACKEND = "llama_cpp_local"
LLAMA_SERVER_EXECUTABLE = "llama-server.exe"
HYMT_GATEWAY_PORT_ENV = "LIVETRANSLATE_HYMT_GATEWAY_PORT"
# Slots stay consistent when subtitle lines are added, removed or reordered.
EXTRA_TARGET_SLOTS = {code: str(slot) for slot, (code, _) in enumerate(TARGET_LANGUAGES, 1)}


def selected_model(settings):
    model = settings.get("model")
    return model if isinstance(model, str) and model in MODEL_ASSETS else LOCAL_TRANSLATION_DEFAULTS["model"]


SAMPLING_GROUPS = {
    "Hy-MT3-1.8B": HYMT_18B_MODELS,
    "Hy-MT3-7B": HYMT_7B_MODELS,
}
SAMPLING_KEYS = {
    model: group for group, models in SAMPLING_GROUPS.items() for model in models
}


def sampling_key(model):
    return SAMPLING_KEYS.get(model, model)


def sampling_options(model, overrides):
    defaults = PLAMO_OPTIONS if model in PLAMO_MODELS else HY_MT_OPTIONS
    options = overrides or {}
    return {**defaults, **(options.get(sampling_key(model)) or {})}


def gateway_url(port):
    return f"http://{LOCAL_HOST}:{port}{CHAT_COMPLETIONS_PATH}" if port else ""


def local_model_config(settings):
    """Only the gateway address and model identity belong to the GUI client."""
    local = settings.get(LOCAL_BACKEND) or {}
    model = selected_model(local)
    plamo = model in PLAMO_MODELS
    # Hy-MT3 keeps the configured port for raw llama-server requests.
    port = local.get("port", SERVER_DEFAULTS["port"]) if plamo else os.environ.get(HYMT_GATEWAY_PORT_ENV)
    return {"model": model, "api_base": gateway_url(port),
            "prompt_profile": PLAMO_PROFILE if plamo else HYMT_PROFILE}


def translation_limit_ms(settings):
    """Return the active GGUF's budget. Sampling groups can span multiple files."""
    local = settings.get(LOCAL_BACKEND) or {}
    if (settings.get("translation_backend", USER_DEFAULTS["translation_backend"]) == LOCAL_BACKEND
            and local.get("max_translate_time_enabled") is True):
        return local.get("max_translate_time_by_model", {}).get(selected_model(local))
    return None


def server_command(settings):
    """Return the effective launch arguments, or None for an API backend."""
    if settings.get("translation_backend", USER_DEFAULTS["translation_backend"]) != LOCAL_BACKEND:
        return None
    local = settings.get(LOCAL_BACKEND) or {}
    model = selected_model(local)
    runtime_dir = resolve_user_path(local.get("llama_path") or LLAMA_DIR).resolve()
    model_dir = resolve_user_path(local.get("model_path") or MODEL_DIR).resolve()
    argv = [str(runtime_dir / LLAMA_SERVER_EXECUTABLE), "-m", str(model_dir / model),
            "--host", LOCAL_HOST]
    for key, default in SERVER_DEFAULTS.items():
        value = local.get(key, default)
        argv.extend((f"--{key.replace('_', '-')}", str(value)))

    options = sampling_options(model, local.get("model_options"))
    for key, flag in (
        ("temperature", "--temp"), ("top_p", "--top-p"), ("top_k", "--top-k"),
        ("min_p", "--min-p"), ("repeat_penalty", "--repeat-penalty"),
    ):
        value = options[key]
        if value is not None:
            argv.extend((flag, str(float(value)) if key != "top_k" else str(int(value))))
    if model in PLAMO_MODELS:
        argv.append("--jinja")
    else:
        # The raw Hy-MT3 prompt already contains the explicit BOS.
        argv.extend(("--override-kv", "tokenizer.ggml.add_bos_token=bool:false", "--alias", model))
    if options["no_prefill_assistant"]:
        argv.append("--no-prefill-assistant")
    return argv
