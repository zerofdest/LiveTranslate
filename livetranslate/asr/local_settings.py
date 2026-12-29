"""CrispASR release, runtime and local model settings."""

from livetranslate.config.defaults import (
    ASR_DEFAULT, HAAS_ASR_MODEL, VAD_DEFAULT, ASR_PARAMETER_DEFAULTS as DEFAULTS,
    PERIODIC_ASR_KEY as PERIODIC_ASR_KEY,
    DEFAULT_ASR_LANGUAGE_MODELS, PERIODIC_ASR_DEFAULTS, PERIODIC_INTERVAL_STEP_MS,
    ASR_VAD_FRAME_MS,
)
from decimal import Decimal
import re

from livetranslate.assets import (
    ASR_MODELS, CRISPASR_EXECUTABLE as CRISPASR_EXECUTABLE, MIN_CRISPASR_VERSION, RECOMMENDED_CRISPASR_VERSION, version_level,
    CRISPASR_RELEASE_URL as CRISPASR_RELEASE_URL,
    CRISPASR_PACKAGES as CRISPASR_PACKAGES, VAD_MODELS as VAD_MODELS,
)
from livetranslate.paths import CRISPASR_DIR, MODEL_DIR, resolve_user_path

CRISPASR_SETTINGS = "crispasr_local"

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
    return "crispasr_version_" + version_level(version, MIN_CRISPASR_VERSION, RECOMMENDED_CRISPASR_VERSION)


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
    )
