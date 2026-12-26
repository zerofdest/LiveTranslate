"""Shared settings for the llama.cpp panel and startup command."""

import os

from livetranslate.config.defaults import API_MODEL_DEFAULTS, DIRECT_TRANSLATOR_THINKING_STYLE

from livetranslate.config.defaults import LOCAL_TRANSLATION_DEFAULTS, USER_DEFAULTS

from livetranslate.config.defaults import LOCAL_HOST, HY_MT_OPTIONS, PLAMO_OPTIONS, SERVER_DEFAULTS
from livetranslate.config.languages import TARGET_LANGUAGES


from livetranslate.translation.local.catalog import MODEL_ASSETS, PLAMO_MODEL, PLAMO_MODELS, HYMT_18B_MODELS, HYMT_7B_MODELS
from livetranslate.translation.protocol import CHAT_COMPLETIONS_PATH


from livetranslate.paths import DEFAULT_LLAMA_DIR, MODEL_DIR as DEFAULT_MODEL_DIR, resolve_user_path
LOCAL_BACKEND = "llama_cpp_local"
LLAMA_SERVER_EXECUTABLE = "llama-server.exe"
HYMT_GATEWAY_PORT_ENV = "LIVETRANSLATE_HYMT_GATEWAY_PORT"
# Slots stay consistent when subtitle lines are added, removed or reordered.
EXTRA_TARGET_SLOTS = {code: str(slot) for slot, (code, _) in enumerate(TARGET_LANGUAGES, 1)}


def selected_model(settings):
    model = settings.get("model")
    return model if model in MODEL_ASSETS else LOCAL_TRANSLATION_DEFAULTS["model"]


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
    """Build the client configuration for the committed local server settings."""
    local = settings.get(LOCAL_BACKEND) or {}
    model = selected_model(local)
    options = sampling_options(model, local.get("model_options") or {})
    port = local.get("port", SERVER_DEFAULTS["port"])
    # Hy-MT3 retains its configured raw llama-server port. The managed launcher
    # supplies the separate translation-only gateway port to the GUI process.
    gateway_port = port if model in PLAMO_MODELS else os.environ.get(HYMT_GATEWAY_PORT_ENV)
    # llama-server's n_predict may be negative (unlimited or context-bound).
    n_predict = local.get("n_predict", SERVER_DEFAULTS["n_predict"])
    return {
        "name": model, "model": model,
        "api_base": gateway_url(gateway_port),
        "api_key": "", "proxy": API_MODEL_DEFAULTS["proxy"],
        "prompt_profile": "plamo3" if model in PLAMO_MODELS else "hymt3",
        "thinking_style": DIRECT_TRANSLATOR_THINKING_STYLE,
        "shared_source_history": True,
        "context_turns": local.get("context_turns", LOCAL_TRANSLATION_DEFAULTS["context_turns"]),
        "overrides": {"temperature": options["temperature"],
                      "max_tokens": n_predict},
    }


def server_command(settings):
    """Return the effective launch arguments, or None for an API backend."""
    if settings.get("translation_backend", USER_DEFAULTS["translation_backend"]) != LOCAL_BACKEND:
        return None
    local = settings.get(LOCAL_BACKEND) or {}
    model = selected_model(local)
    runtime_dir = resolve_user_path(local.get("llama_path") or DEFAULT_LLAMA_DIR).resolve()
    model_dir = resolve_user_path(local.get("model_path") or DEFAULT_MODEL_DIR).resolve()
    argv = [str(runtime_dir / LLAMA_SERVER_EXECUTABLE), "-m", str(model_dir / model),
            "--host", LOCAL_HOST]
    for key, default in SERVER_DEFAULTS.items():
        value = local.get(key, default)
        argv.extend((f"--{key.replace('_', '-')}", str(value)))

    options = sampling_options(model, local.get("model_options") or {})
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
