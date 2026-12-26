"""CrispASR release, runtime and local model settings."""

from livetranslate.config.defaults import (
    ASR_DEFAULT, HAAS_ASR_MODEL, VAD_DEFAULT, ASR_PARAMETER_DEFAULTS as DEFAULTS, PERIODIC_ASR_KEY,
    DEFAULT_ASR_LANGUAGE_MODELS, PERIODIC_ASR_DEFAULTS, PERIODIC_INTERVAL_STEP_MS,
    ASR_VAD_FRAME_MS,
)
from decimal import Decimal
import re

from livetranslate.translation.local.catalog import Asset
from livetranslate.paths import CRISPASR_DIR, MODEL_DIR, resolve_user_path

CRISPASR_SETTINGS = "crispasr_local"
CRISPASR_EXECUTABLE = "crispasr.exe"
CRISPASR_VERSION = (0, 8, 60)  # Baseline ABI; --help must also advertise the ensemble.
CRISPASR_REQUIRED_COMMIT = "13647155160146c922dca0176cde0a43e1b0ac52"
CRISPASR_ADAPTED_COMMIT = "c8621443d678b8335fb980ce93697b904a3c345b"
# No compatible prebuilt release is published yet. Keep the old catalog
# for hardware/package metadata; setup must retain a verified current build.
CRISPASR_RELEASE_URL = "https://github.com/CrispStrobe/CrispASR/releases/tag/v0.8.60"
CRISPASR_DOWNLOAD_URL = "https://github.com/CrispStrobe/CrispASR/releases/download/v0.8.60"
CRISPASR_PACKAGES = tuple(
    Asset(filename, f"{CRISPASR_DOWNLOAD_URL}/{filename}", size, sha256,
          runtime_executable=CRISPASR_EXECUTABLE)
    for variant, size, sha256 in (
        ("cuda13.zip", "587 MB", "854fadd5bd1db27022a4de23519893ac563b4ef179e43e71e82334ef4612c097"), 
        ("cuda.zip", "800 MB", "e5f728c0238c8b89b798954d4ed14461f3f56d1ce13228c45c421477a6a1bd30"),
        ("cuda126.zip", "750 MB", "89e0c179d42467fdf776f97a6ef698ffd9e5d42fc3a505eb927837fb3cfc8384"),
        ("cuda13-non-cuda.zip", "204 MB", "12991a8b8508ceb0ed6491c82822530da5cda42f34815cf15624d91a69999a84"),   
        ("cuda-non-cuda.zip", "247 MB", "1df6a43e89d90c411ab6dc236a5ece5cb50b29147c20c2178bf66e957462a28e"),
        ("cuda126-non-cuda.zip", "331 MB", "ea6869a60b342fd65510d3056319b3d31d25a89dcc021e651058f9236f6cf0c3"),
        ("vulkan.zip", "36.4 MB", "2cc6efa693eb5bec9cc9bce2d46f4c9e88c6af8d851b571d1f2839358fccdb3d"),
        ("cpu.zip", "9.55 MB", "fb8627056e18729c10128e542eb64792ccf77083c2a4f66a14999b37f1d19cbb"),
        ("cpu-legacy.zip", "8.99 MB", "4b07de82322b5ab40d73e5376a59217867658bab17e11fe5c0eda07d5ca28f34"),
    )
    for filename in (f"crispasr-windows-x86_64-{variant}",)
)
ASR_MODELS = {
    name: Asset(f"{name}-q8_0.gguf",
                f"https://huggingface.co/cstr/{repo}/resolve/main/{name}-q8_0.gguf?download=true")
    for name, repo in (
        ("cohere-transcribe-2", "cohere-transcribe-2.0-GGUF"),
        ("cohere-transcribe-2-nano", "cohere-transcribe-2.0-nano-GGUF"),
    )
}
ASR_MODELS[HAAS_ASR_MODEL] = Asset(
    "haas-ja-v1.5-q8_0.gguf",
    "https://huggingface.co/cstr/Haas-ja-v1.5-GGUF/resolve/main/haas-ja-v1.5-q8_0.gguf?download=true",
    "656 MB",
    "f28ef2fb29850a0b9994e7dbfecf180b45a44227f48b065db04d9a5669bb1c55",
)
# The VAD is one fixed ensemble with two independently downloaded files.
# Tuple order matches the native "silero-path+euphon-path" model specification.
VAD_MODELS = {
    VAD_DEFAULT: (
        Asset(
            "ggml-silero-v6.3.0.bin",
            "https://huggingface.co/cstr/silero-vad-GGUF/resolve/baa429e63d02402131ff3ed4369e9b40d4981627/ggml-silero-v6.3.0.bin?download=true",
            "885 KB",
            model_magic=(b"GGUF", b"ggml", b"lmgg"),
        ),
        Asset(
            "euphon-vad-r-q8_0.gguf",
            "https://huggingface.co/tetiai/euphon-vad-r-GGUF/resolve/b5aae6f9348292cd5b737601e8eedbc9fb87d5cc/euphon-vad-r-q8_0.gguf?download=true",
            "7.17 MB",
        ),
    ),
}
# Shared by every ASR model. Keep overrides directly under crispasr_local,
# not under a model name.
MAX_SPEECH_MIN_S = ASR_VAD_FRAME_MS / 1000
MAX_SPEECH_MAX_S = 3600.0
PERIODIC_MAX_SPEECH_MIN_S = 2 * PERIODIC_INTERVAL_STEP_MS / 1000


def periodic_interval_max_ms(max_speech):
    """Largest whole VAD frame interval not exceeding half of Max speech."""
    step = PERIODIC_INTERVAL_STEP_MS
    return int(Decimal(str(max_speech)) * 500 // step) * step


def asr_models_for_language_group(group):
    return tuple(model for model in ASR_MODELS if group == "ja" or model != HAAS_ASR_MODEL)


def normalize_asr_language_models(value):
    preferences = value if isinstance(value, dict) else {}
    return {
        group: preferences[group] if preferences.get(group) in asr_models_for_language_group(group) else default
        for group, default in DEFAULT_ASR_LANGUAGE_MODELS.items()
    }


def shared_asr_parameters(settings):
    """Resolve the single global ASR parameter set, independent of asr_model."""
    return {key: settings.get(key, default) for key, default in DEFAULTS.items()}


def periodic_asr_parameters(settings):
    overrides = settings.get("periodic_asr_parameters")
    overrides = overrides if isinstance(overrides, dict) else {}
    return {key: overrides.get(key, default) for key, default in PERIODIC_ASR_DEFAULTS.items()}


def parse_crispasr_version(output):
    """Read the version field of crispasr.exe --version, not git/build dates."""
    match = re.search(r"(?m)^\s*version\s*:\s*(\d+)\.(\d+)\.(\d+)[ \t]*\r?$", output)
    return tuple(map(int, match.groups())) if match else None


def version_status(version):
    if version is None:
        return "crispasr_version_failed"
    if version < CRISPASR_VERSION:
        return "crispasr_version_old"
    return "crispasr_version_ok"

def asr_restart_key(settings):
    """Only DLL/model identity changes require the managed app restart.

    VAD segmentation and source-language selection are live settings.
    Compare resolved paths, not how the user spelled the same directory.
    """
    local = settings.get(CRISPASR_SETTINGS) or {}
    return (
        resolve_user_path(local.get("crispasr_path") or CRISPASR_DIR).resolve(),
        local.get("asr_model") or ASR_DEFAULT,
        resolve_user_path(local.get("model_path") or MODEL_DIR).resolve(),
        VAD_DEFAULT,
        resolve_user_path(local.get("vad_model_path") or MODEL_DIR).resolve(),
    )
