"""Shared settings for the llama.cpp panel and startup command."""

from os.path import expanduser
from pathlib import Path

from llama_downloads import (
    MODEL_ASSETS, PLAMO_MODEL, PLAMO_MODELS, HYMT_18B_MODELS, HYMT_7B_MODELS,
)


APP_DIR = Path(__file__).resolve().parent
DEFAULT_LLAMA_DIR = APP_DIR / "llama.cpp"
DEFAULT_MODEL_DIR = APP_DIR / "models"
LOCAL_BACKEND = "llama_cpp_local"
LLAMA_SERVER_EXECUTABLE = "llama-server.exe"
HY_MT_OPTIONS = {
    "temperature": 0.7,
    "top_p": 0.6,
    "top_k": 20,
    "min_p": 0.0,
    "repeat_penalty": 1.05,
    "no_prefill_assistant": False,
}
PLAMO_OPTIONS = {
    "temperature": 0.0,
    "top_p": None,
    "top_k": None,
    "min_p": None,
    "repeat_penalty": None,
    "no_prefill_assistant": True,
}
SERVER_DEFAULTS = {
    "ctx_size": 768,
    "n_predict": 384,
    "parallel": 1,
    "host": "127.0.0.1",
    "port": 9999,
    "cache_ram": 0,
}


def selected_model(settings):
    model = settings.get("model")
    return model if model in MODEL_ASSETS else PLAMO_MODEL


# Order of filenames also defines precedence for conflicting legacy overrides.
SAMPLING_GROUPS = {
    "Hy-MT3-1.8B": HYMT_18B_MODELS,
    "Hy-MT3-7B": HYMT_7B_MODELS,
}
SAMPLING_KEYS = {
    model: group for group, models in SAMPLING_GROUPS.items() for model in models
}


def sampling_key(model):
    return SAMPLING_KEYS.get(model, model)


def normalize_model_options(overrides):
    """Migrate per-quantization options to one entry per Hy-MT3 model size."""
    normalized = dict(overrides or {})
    for group, models in SAMPLING_GROUPS.items():
        if group not in normalized:
            for model in models:
                if isinstance(normalized.get(model), dict):
                    normalized[group] = normalized[model].copy()
                    break
        for model in models:
            normalized.pop(model, None)
    return normalized


def sampling_options(model, overrides):
    defaults = PLAMO_OPTIONS if model in PLAMO_MODELS else HY_MT_OPTIONS
    options = normalize_model_options(overrides)
    return {**defaults, **(options.get(sampling_key(model)) or {})}


def local_model_config(settings):
    """Build the client configuration for the committed local server settings."""
    local = settings.get(LOCAL_BACKEND) or {}
    model = selected_model(local)
    host = (local.get("host") or SERVER_DEFAULTS["host"]).strip()
    if host in ("0.0.0.0", "::", "[::]"):
        host = "127.0.0.1"
    elif ":" in host and not host.startswith("["):
        host = f"[{host}]"
    options = sampling_options(model, local.get("model_options") or {})
    port = local.get("port", SERVER_DEFAULTS["port"])
    api_base = (f"http://127.0.0.1:{port}/translate" if model in PLAMO_MODELS
                else f"http://{host}:{port}/v1")
    # llama-server's n_predict may be negative (unlimited or context-bound).
    n_predict = local.get("n_predict", SERVER_DEFAULTS["n_predict"])
    return {
        "name": model, "model": model,
        "api_base": api_base,
        "api_key": "", "proxy": "none",
        "prompt_profile": "plamo3" if model in PLAMO_MODELS else "hymt3",
        "thinking_style": "off",
        "context_turns": local.get("context_turns", 3) if model in PLAMO_MODELS else 0,
        "overrides": {"temperature": options["temperature"],
                      "max_tokens": n_predict},
    }


def server_command(settings):
    """Return the effective launch arguments, or None for an API backend."""
    if settings.get("translation_backend") != LOCAL_BACKEND:
        return None
    local = settings.get(LOCAL_BACKEND) or {}
    model = selected_model(local)
    runtime_dir = APP_DIR / Path(expanduser(local.get("llama_path") or DEFAULT_LLAMA_DIR))
    model_dir = APP_DIR / Path(expanduser(local.get("model_path") or DEFAULT_MODEL_DIR))
    argv = [str(runtime_dir / LLAMA_SERVER_EXECUTABLE), "-m", str(model_dir / model)]
    for key, default in SERVER_DEFAULTS.items():
        value = local.get(key, default)
        if key == "host":
            value = (value or "").strip() or default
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
    if options["no_prefill_assistant"]:
        argv.append("--no-prefill-assistant")
    return argv
