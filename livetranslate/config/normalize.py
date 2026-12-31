"""Resolve shipped and saved runtime defaults without constructing GUI widgets."""
from copy import deepcopy
import math

from livetranslate.config.defaults import (
    USER_DEFAULTS, DEFAULT_STYLE, DEFAULT_SUBTITLE_WIN_SETTINGS, STYLE_PRESETS,
    ASR_LANGUAGE_MODELS_KEY, HAAS_REMINDER_DISMISSED, ASR_PARAMETER_DEFAULTS, SERVER_DEFAULTS, LOCAL_TRANSLATION_DEFAULTS,
    PERIODIC_ASR_KEY, PERIODIC_ASR_DEFAULT, PERIODIC_ASR_DEFAULTS, PERIODIC_INTERVAL_STEP_MS,
    OBS_DEFAULT_PORT, OBS_MIN_PORT,
)
from livetranslate.asr.local_settings import (
    CRISPASR_SETTINGS, MAX_SPEECH_MIN_S, MAX_SPEECH_MAX_S,
    PERIODIC_MAX_SPEECH_MIN_S, periodic_asr_parameters, periodic_interval_max_ms,
)
from livetranslate.translation.history import MAX_CONTEXT_TURNS
from livetranslate.translation.local.config import LOCAL_BACKEND, selected_model, sampling_key, sampling_options
from livetranslate.assets import ASR_DEFAULT, ASR_MODELS, MODEL_ASSETS, VAD_DEFAULT
from livetranslate.paths import CRISPASR_DIR, MODEL_DIR, LLAMA_DIR
from livetranslate.subtitles.defaults import _merge_settings


def _bounded(value, default, lower, upper, *, integer=True):
    if type(value) not in (int, float) or not math.isfinite(value):
        value = default
    value = max(lower, min(upper, value))
    return int(value) if integer else round(float(value), 3)


def _path(value, default):
    return str(value).strip() if value and str(value).strip() != str(default) else ""


def ui_font_family(value):
    return (value.strip() if isinstance(value, str) else "") or USER_DEFAULTS["ui_font_family"]


def startup_asr(saved):
    """Use the same model, paths and VAD parameters for preload and live startup."""
    raw_asr = saved.get(CRISPASR_SETTINGS)
    raw_asr = raw_asr if isinstance(raw_asr, dict) else {}
    model = raw_asr.get("asr_model")
    asr = {"asr_model": model if isinstance(model, str) and model in ASR_MODELS else ASR_DEFAULT,
           "vad_model": VAD_DEFAULT}
    for key, default in (("crispasr_path", CRISPASR_DIR), ("model_path", MODEL_DIR)):
        asr[key] = _path(raw_asr.get(key), default)
    asr_ranges = {
        "max_speech": (MAX_SPEECH_MIN_S, MAX_SPEECH_MAX_S, False),
        "vad_threshold": (0, 1, False), "neg_threshold": (0, 1, False),
        "vad_min_silence_duration_ms": (0, 2**31-1, True),
        "vad_min_speech_duration_ms": (0, 2**31-1, True),
    }
    for key, (low, high, integer) in asr_ranges.items():
        asr[key] = _bounded(raw_asr.get(key), ASR_PARAMETER_DEFAULTS[key], low, high, integer=integer)
    asr[PERIODIC_ASR_KEY] = raw_asr.get(PERIODIC_ASR_KEY, PERIODIC_ASR_DEFAULT) is True
    periodic = periodic_asr_parameters(raw_asr)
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
    return asr


def startup_values(saved):
    """Return the effective settings; never write defaults back implicitly."""
    result = {key: saved.get(key, value) for key, value in USER_DEFAULTS.items()}
    for key in ("ui_lang", "models", "asr_language", "target_language", "translation_prompts",
                ASR_LANGUAGE_MODELS_KEY, HAAS_REMINDER_DISMISSED,
                "overlay_x", "overlay_y", "overlay_w", "overlay_h", "panel_x", "panel_y", "panel_h"):
        if key in saved:
            result[key] = deepcopy(saved[key])
    # Seed the target once, before Quick Start and Custom share the first save.
    # Later UI changes must not replace a user's translation language.
    if not result.get("target_language"):
        from livetranslate.i18n import UI_LANGUAGES, get_lang
        ui = result.get("ui_lang")
        if not isinstance(ui, str) or ui not in dict(UI_LANGUAGES):
            ui = get_lang()
        result["target_language"] = {"zh": "zh-hans", "zh_TW": "zh-hant"}.get(ui, ui)
    # Optional Settings-window geometry: discard malformed saved values.
    for key in ("panel_x", "panel_y", "panel_h"):
        value = result.get(key)
        if type(value) is not int or not -(2**31) <= value < 2**31 or (key == "panel_h" and value <= 0):
            result.pop(key, None)
    result["ui_font_family"] = ui_font_family(result["ui_font_family"])
    result["timeout"] = _bounded(result["timeout"], USER_DEFAULTS["timeout"], 1, 60)
    if type(result["hide_same_language_subtitles"]) is not bool:
        result["hide_same_language_subtitles"] = USER_DEFAULTS["hide_same_language_subtitles"]

    result[CRISPASR_SETTINGS] = startup_asr(saved)
    raw_local = saved.get(LOCAL_BACKEND)
    raw_local = raw_local if isinstance(raw_local, dict) else {}
    local = {key: raw_local[key] for key in ("glossary_enabled", "glossary_revision", "glossary_prepared_path")
             if key in raw_local}
    local["model"] = selected_model(raw_local)
    # The previous scalar had no model identity. Never apply it to another GGUF.
    local["max_translate_time_enabled"] = raw_local.get("max_translate_time_enabled") is True
    times = raw_local.get("max_translate_time_by_model")
    local["max_translate_time_by_model"] = {
        model: ms for model, ms in times.items()
        if model in MODEL_ASSETS and (ms is None or type(ms) is int and 1 <= ms <= 2**31 - 1)
    } if isinstance(times, dict) else {}
    local["context_turns"] = _bounded(raw_local.get("context_turns"),
        LOCAL_TRANSLATION_DEFAULTS["context_turns"], 0, MAX_CONTEXT_TURNS)
    local["glossary_path"] = str(raw_local.get("glossary_path") or "").strip()
    local["llama_path"] = _path(raw_local.get("llama_path"), LLAMA_DIR)
    local["model_path"] = _path(raw_local.get("model_path"), MODEL_DIR)
    for key, low, high in (("ctx_size", 0, 2**31-1), ("n_predict", -2, 2**31-1),
                           ("parallel", -1, 2**31-1), ("port", 1, 65535), ("cache_ram", -1, 2**31-1)):
        local[key] = _bounded(raw_local.get(key), SERVER_DEFAULTS[key], low, high)
    options = raw_local.get("model_options")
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

    raw_style = saved.get("style")
    style = {**DEFAULT_STYLE, **raw_style} if isinstance(raw_style, dict) else DEFAULT_STYLE.copy()
    for key in ("bg_opacity", "header_opacity"):
        value = _bounded(style[key], DEFAULT_STYLE[key], 0, 255)
        style[key] = round(round(value / 255 * 100) / 100 * 255)
    for key, low, high in (("border_radius", 0, 30), ("original_font_size", 6, 24),
                           ("translation_font_size", 6, 24), ("window_opacity", 30, 100)):
        style[key] = _bounded(style[key], DEFAULT_STYLE[key], low, high)
    if style["preset"] not in {*STYLE_PRESETS, "custom"}:
        style["preset"] = "custom"
    result["style"] = style
    raw_subtitle = saved.get("subtitle_mode")
    subtitle = _merge_settings(DEFAULT_SUBTITLE_WIN_SETTINGS, raw_subtitle if isinstance(raw_subtitle, dict) else None)
    subtitle["obs_enabled"] = subtitle["obs_enabled"] is True
    port = subtitle["obs_port"]
    if type(port) is not int or not OBS_MIN_PORT <= port <= 65535:
        subtitle["obs_port"] = OBS_DEFAULT_PORT
    result["subtitle_mode"] = subtitle
    return result
