"""Resolve shipped and saved runtime defaults without constructing GUI widgets."""
from copy import deepcopy
import math

from livetranslate.config.settings import _migrate_settings
from livetranslate.config.defaults import (
    USER_DEFAULTS, DEFAULT_STYLE, DEFAULT_SUBTITLE_WIN_SETTINGS, STYLE_PRESETS,
    ASR_DEFAULT, VAD_DEFAULT, ASR_PARAMETER_DEFAULTS, SERVER_DEFAULTS, LOCAL_TRANSLATION_DEFAULTS,
    PERIODIC_ASR_KEY, PERIODIC_ASR_DEFAULT, PERIODIC_ASR_DEFAULTS, PERIODIC_INTERVAL_STEP_MS,
    OBS_DEFAULT_PORT, OBS_MIN_PORT,
)
from livetranslate.asr.local_settings import (
    CRISPASR_SETTINGS, ASR_MODELS, MAX_SPEECH_MIN_S, MAX_SPEECH_MAX_S,
    PERIODIC_MAX_SPEECH_MIN_S, periodic_asr_parameters, periodic_interval_max_ms,
)
from livetranslate.translation.local.config import LOCAL_BACKEND, selected_model, sampling_key, sampling_options
from livetranslate.translation.local.catalog import MODEL_ASSETS
from livetranslate.paths import CRISPASR_DIR, MODEL_DIR, DEFAULT_LLAMA_DIR
from livetranslate.subtitles.defaults import _merge_settings


def _bounded(value, default, lower, upper, *, integer=True):
    if type(value) not in (int, float) or not math.isfinite(value):
        value = default
    # Match the existing QSpinBox/QDoubleSpinBox ranges for startup.
    value = max(lower, min(upper, value))
    return int(value) if integer else round(float(value), 3)


def _path(value, default):
    return str(value).strip() if value and str(value).strip() != str(default) else ""


def ui_font_family(value):
    return (value.strip() if isinstance(value, str) else "") or USER_DEFAULTS["ui_font_family"]


def startup_values(saved):
    """Return the effective settings; never write defaults back implicitly."""
    result = _migrate_settings(deepcopy(saved), migrate_periodic_timing=True)
    for key, value in USER_DEFAULTS.items():
        result.setdefault(key, value)
    # Optional Settings-window geometry: discard malformed saved values.
    for key in ("panel_x", "panel_y", "panel_h"):
        value = result.get(key)
        if type(value) is not int or not -(2**31) <= value < 2**31 or (key == "panel_h" and value <= 0):
            result.pop(key, None)
    result["ui_font_family"] = ui_font_family(result["ui_font_family"])
    result["timeout"] = _bounded(result["timeout"], USER_DEFAULTS["timeout"], 1, 60)
    if type(result["hide_same_language_subtitles"]) is not bool:
        result["hide_same_language_subtitles"] = USER_DEFAULTS["hide_same_language_subtitles"]

    raw_asr = result.get(CRISPASR_SETTINGS)
    asr = dict(raw_asr) if isinstance(raw_asr, dict) else {}
    asr["asr_model"] = asr.get("asr_model") if asr.get("asr_model") in ASR_MODELS else ASR_DEFAULT
    asr["vad_model"] = VAD_DEFAULT  # Fixed ensemble, including legacy saved selections.
    for key, default in (("crispasr_path", CRISPASR_DIR), ("model_path", MODEL_DIR), ("vad_model_path", MODEL_DIR)):
        asr[key] = _path(asr.get(key), default)
    asr_ranges = {
        "max_speech": (MAX_SPEECH_MIN_S, MAX_SPEECH_MAX_S, False),
        "vad_threshold": (0, 1, False), "neg_threshold": (0, 1, False),
        "vad_min_silence_duration_ms": (0, 2**31-1, True),
        "vad_min_speech_duration_ms": (0, 2**31-1, True),
    }
    for key, (low, high, integer) in asr_ranges.items():
        asr[key] = _bounded(asr.get(key), ASR_PARAMETER_DEFAULTS[key], low, high, integer=integer)
    asr[PERIODIC_ASR_KEY] = asr.get(PERIODIC_ASR_KEY, PERIODIC_ASR_DEFAULT) is True
    periodic = periodic_asr_parameters(asr)
    periodic["max_speech"] = _bounded(
        periodic["max_speech"], PERIODIC_ASR_DEFAULTS["max_speech"],
        PERIODIC_MAX_SPEECH_MIN_S, MAX_SPEECH_MAX_S, integer=False)
    key = "vad_min_silence_duration_ms"
    periodic[key] = _bounded(periodic[key], PERIODIC_ASR_DEFAULTS[key], 0, 2**31-1)
    step = PERIODIC_INTERVAL_STEP_MS
    key = "periodic_interval_ms"
    periodic[key] = _bounded(periodic[key], PERIODIC_ASR_DEFAULTS[key], step,
                             periodic_interval_max_ms(periodic["max_speech"])) // step * step
    asr["periodic_asr_parameters"] = periodic
    asr.pop("port", None)
    result[CRISPASR_SETTINGS] = asr
    result.pop("crispasr_url", None)
    result.pop("max_speech_duration", None)

    raw_local = result.get(LOCAL_BACKEND)
    local = dict(raw_local) if isinstance(raw_local, dict) else {}
    local["model"] = selected_model(local)
    local["context_turns"] = _bounded(local.get("context_turns"), LOCAL_TRANSLATION_DEFAULTS["context_turns"], 0, 20)
    local["glossary_path"] = str(local.get("glossary_path") or "").strip()
    local["llama_path"] = _path(local.get("llama_path"), DEFAULT_LLAMA_DIR)
    local["model_path"] = _path(local.get("model_path"), MODEL_DIR)
    local.pop("host", None)
    for key, low, high in (("ctx_size", 0, 2**31-1), ("n_predict", -2, 2**31-1),
                           ("parallel", -1, 2**31-1), ("port", 1, 65535), ("cache_ram", -1, 2**31-1)):
        local[key] = _bounded(local.get(key), SERVER_DEFAULTS[key], low, high)
    options = local.get("model_options") or {}
    valid_keys = {sampling_key(model) for model in MODEL_ASSETS}
    options = {key: dict(value) for key, value in options.items()
               if key in valid_keys and isinstance(value, dict)} if isinstance(options, dict) else {}
    current = sampling_options(local["model"], options)
    for key, low, high, integer in (("temperature", 0, 100, False), ("top_p", 0, 1, False),
                                    ("top_k", -1, 2**31-1, True), ("min_p", 0, 1, False),
                                    ("repeat_penalty", 0, 100, False)):
        if current[key] is not None:
            current[key] = _bounded(current[key], 0, low, high, integer=integer)
    current["no_prefill_assistant"] = bool(current["no_prefill_assistant"])
    options[sampling_key(local["model"])] = current
    local["model_options"] = options
    result[LOCAL_BACKEND] = local

    style = {**DEFAULT_STYLE, **(result.get("style") or {})}
    for key in ("bg_opacity", "header_opacity"):
        value = _bounded(style[key], DEFAULT_STYLE[key], 0, 255)
        style[key] = round(round(value / 255 * 100) / 100 * 255)
    for key, low, high in (("border_radius", 0, 30), ("original_font_size", 6, 24),
                           ("translation_font_size", 6, 24), ("window_opacity", 30, 100)):
        style[key] = _bounded(style[key], DEFAULT_STYLE[key], low, high)
    if style["preset"] not in {*STYLE_PRESETS, "custom"}:
        style["preset"] = "custom"
    result["style"] = style
    raw_subtitle = result.get("subtitle_mode")
    subtitle = _merge_settings(DEFAULT_SUBTITLE_WIN_SETTINGS, raw_subtitle if isinstance(raw_subtitle, dict) else None)
    subtitle["obs_enabled"] = subtitle["obs_enabled"] is True
    port = subtitle["obs_port"]
    if type(port) is not int or not OBS_MIN_PORT <= port <= 65535:
        subtitle["obs_port"] = OBS_DEFAULT_PORT
    result["subtitle_mode"] = subtitle
    return result
