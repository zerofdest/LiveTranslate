"""Single source of shipped application settings.

Edit values here for new installations or missing settings. Existing committed
user settings (data/user_settings.json) continue to take precedence.
This module is independent of UI, native runtimes and filesystem I/O.
"""


DEFAULT_TARGET_LANGUAGE = "en"
DEFAULT_SOURCE_LANGUAGE = "auto"
DEFAULT_UI_LANGUAGE = "en"
DEFAULT_UI_FONT_FAMILY = "Segoe UI"
DEFAULT_UI_FONT_SIZE = 9

# One shared timing grid for capture, paired VAD and periodic ASR.
ASR_SAMPLE_RATE = 16000
ASR_VAD_FRAME_MS = 20
ASR_VAD_FRAME_SAMPLES = ASR_SAMPLE_RATE * ASR_VAD_FRAME_MS // 1000
PERIODIC_FIRST_TRIGGER_MS = 2000

# ASR filler-only segments discarded before subtitles and translation.
ASR_IGNORED_TEXTS = frozenset({"あっ", "うん", "その", "えっ", "あの", "Okay", "Ha", 
                               "Ah", "Yeah", "Oh", "おい", "はい", "はっ", "はね", 
                               "ねっ"})


# Startup configuration (formerly resources/config.yaml).
STARTUP_CONFIG = {
    "audio": {
        "device": None,
        "sample_rate": ASR_SAMPLE_RATE,
        "chunk_duration": ASR_VAD_FRAME_MS / 1000,
    },
    "asr": {"language": DEFAULT_SOURCE_LANGUAGE},
    "translation": {
        "api_base": "http://127.0.0.1:1234/v1",
        "api_key": "none",
        "model": "hunyuan-mt-chimera-7b",
        "target_language": DEFAULT_TARGET_LANGUAGE,
        "context_turns": 0,
        "max_tokens": 256,
        "temperature": 0.3,
    },
}


# Shared translation API defaults (seconds).
API_TIMEOUT = 5
API_CONNECT_TIMEOUT = 5.0


# Settings stored in user_settings.json (missing keys use these values).
USER_DEFAULTS = {
    "ui_font_family": DEFAULT_UI_FONT_FAMILY,
    "active_model": 0,
    "audio_device": STARTUP_CONFIG["audio"]["device"],  # system output
    "mic_device": None,  # disabled
    "translation_backend": "llama_cpp_local",
    "timeout": API_TIMEOUT,
    "hide_same_language_subtitles": True,
}
API_MODEL_DEFAULTS = {
    "name": "",
    "api_base": "",
    "api_key": "",
    "model": "",
    "proxy": "none",
    "thinking_style": "auto",
    "json_response": False,
    "context_turns": STARTUP_CONFIG["translation"]["context_turns"],
    "input_price": 0,
    "output_price": 0,
}
API_OVERRIDE_DEFAULTS = {
    "temperature": STARTUP_CONFIG["translation"]["temperature"],
    "top_p": 1.0,
    "max_tokens": STARTUP_CONFIG["translation"]["max_tokens"],
    "frequency_penalty": 0.0,
    "presence_penalty": 0.0,
    "seed": 0,
}
DIRECT_TRANSLATOR_THINKING_STYLE = "off"
GLOSSARY_INDEX_FORMAT = "shared-index-v1"
LOCAL_TRANSLATION_DEFAULTS = {
    "model": "plamo-3-translate-2b-Q4_K_M.gguf",
    "llama_path": "llama.cpp",
    "model_path": "models",
    "context_turns": 3,
    "glossary_path": "",
    "glossary_enabled": False,
    "glossary_format": GLOSSARY_INDEX_FORMAT,
}
ASR_PATH_DEFAULTS = {
    "crispasr_path": "CrispASR",
}
OVERLAY_DEFAULTS = {
    "click_through": False,
    "topmost": True,
    "auto_scroll": True,
    "taskbar": False,
    "width": 620,
    "height": 500,
    "max_messages": 50,
    "right_margin": 20,
    "bottom_margin": 60,
}


# Local ASR/VAD defaults.
ASR_DEFAULT = "cohere-transcribe-2"
HAAS_ASR_MODEL = "haas-ja-v1.5"
ASR_LANGUAGE_MODELS_KEY = "asr_language_models"
DEFAULT_ASR_LANGUAGE_MODELS = {"ja": HAAS_ASR_MODEL, "other": ASR_DEFAULT}

VAD_DEFAULT = "silero+euphon"

ASR_PARAMETER_DEFAULTS = {
    "max_speech": 5.0,  # seconds
    "vad_threshold": 0.5,
    "vad_min_silence_duration_ms": 250,
    "vad_min_speech_duration_ms": 320,
    "neg_threshold": 0.35,
}


PERIODIC_ASR_KEY = "periodic_asr"
PERIODIC_ASR_DEFAULT = True
PERIODIC_INTERVAL_STEP_MS = ASR_VAD_FRAME_MS
PERIODIC_ASR_DEFAULTS = {
    "periodic_interval_ms": PERIODIC_FIRST_TRIGGER_MS,
    "max_speech": 10.0,
    "vad_min_silence_duration_ms": 1000,
}

# Local translation server and sampling defaults.
LOCAL_HOST = "127.0.0.1"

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
    "port": 9999,
    "cache_ram": 0,
}


# Overlay style and selectable presets.
DEFAULT_STYLE = {
    "preset": "default",
    "bg_color": "#000000",
    "bg_opacity": 240,
    "header_color": "#1a1a2e",
    "header_opacity": 230,
    "border_radius": 8,
    "original_font_family": "Microsoft YaHei",
    "translation_font_family": "Microsoft YaHei",
    "original_font_size": 11,
    "translation_font_size": 14,
    "original_color": "#cccccc",
    "translation_color": "#ffffff",
    "timestamp_color": "#888899",
    "window_opacity": 95,
}

_BASE = DEFAULT_STYLE

STYLE_PRESETS = {
    "default": dict(_BASE),
    "transparent": {
        **_BASE,
        "preset": "transparent",
        "bg_opacity": 120,
        "header_opacity": 120,
        "window_opacity": 70,
    },
    "compact": {
        **_BASE,
        "preset": "compact",
        "original_font_size": 9,
        "translation_font_size": 11,
    },
    "light": {
        **_BASE,
        "preset": "light",
        "bg_color": "#e8e8f0",
        "bg_opacity": 230,
        "header_color": "#c8c8d8",
        "header_opacity": 220,
        "original_color": "#333333",
        "translation_color": "#111111",
        "timestamp_color": "#666688",
    },
    "dracula": {
        **_BASE,
        "preset": "dracula",
        "bg_color": "#282a36",
        "bg_opacity": 235,
        "header_color": "#44475a",
        "header_opacity": 230,
        "original_color": "#f8f8f2",
        "translation_color": "#f8f8f2",
        "timestamp_color": "#6272a4",
    },
    "nord": {
        **_BASE,
        "preset": "nord",
        "bg_color": "#2e3440",
        "bg_opacity": 235,
        "header_color": "#3b4252",
        "header_opacity": 230,
        "original_color": "#d8dee9",
        "translation_color": "#eceff4",
        "timestamp_color": "#4c566a",
    },
    "monokai": {
        **_BASE,
        "preset": "monokai",
        "bg_color": "#272822",
        "bg_opacity": 235,
        "header_color": "#3e3d32",
        "header_opacity": 230,
        "original_color": "#f8f8f2",
        "translation_color": "#f8f8f2",
        "timestamp_color": "#75715e",
    },
    "solarized": {
        **_BASE,
        "preset": "solarized",
        "bg_color": "#002b36",
        "bg_opacity": 235,
        "header_color": "#073642",
        "header_opacity": 230,
        "original_color": "#839496",
        "translation_color": "#eee8d5",
        "timestamp_color": "#586e75",
    },
    "gruvbox": {
        **_BASE,
        "preset": "gruvbox",
        "bg_color": "#282828",
        "bg_opacity": 235,
        "header_color": "#3c3836",
        "header_opacity": 230,
        "original_color": "#ebdbb2",
        "translation_color": "#fbf1c7",
        "timestamp_color": "#928374",
    },
    "tokyo_night": {
        **_BASE,
        "preset": "tokyo_night",
        "bg_color": "#1a1b26",
        "bg_opacity": 235,
        "header_color": "#24283b",
        "header_opacity": 230,
        "original_color": "#a9b1d6",
        "translation_color": "#c0caf5",
        "timestamp_color": "#565f89",
    },
    "catppuccin": {
        **_BASE,
        "preset": "catppuccin",
        "bg_color": "#1e1e2e",
        "bg_opacity": 235,
        "header_color": "#313244",
        "header_opacity": 230,
        "original_color": "#cdd6f4",
        "translation_color": "#cdd6f4",
        "timestamp_color": "#6c7086",
    },
    "one_dark": {
        **_BASE,
        "preset": "one_dark",
        "bg_color": "#282c34",
        "bg_opacity": 235,
        "header_color": "#3e4452",
        "header_opacity": 230,
        "original_color": "#abb2bf",
        "translation_color": "#e5c07b",
        "timestamp_color": "#636d83",
    },
    "everforest": {
        **_BASE,
        "preset": "everforest",
        "bg_color": "#2d353b",
        "bg_opacity": 235,
        "header_color": "#343f44",
        "header_opacity": 230,
        "original_color": "#d3c6aa",
        "translation_color": "#d3c6aa",
        "timestamp_color": "#859289",
    },
    "kanagawa": {
        **_BASE,
        "preset": "kanagawa",
        "bg_color": "#1f1f28",
        "bg_opacity": 235,
        "header_color": "#2a2a37",
        "header_opacity": 230,
        "original_color": "#dcd7ba",
        "translation_color": "#dcd7ba",
        "timestamp_color": "#54546d",
    },
}


# Standalone subtitle settings.
OBS_DEFAULT_PORT = 8765
OBS_MIN_PORT = 1024
SUBTITLE_LINE_DEFAULTS = {'type': 'original',
 'enabled': True,
 'font_family': 'Microsoft YaHei',
 'font_size': 21,
 'color': '#FFFFFF',
 'opacity': 255,
 'outline_enabled': True,
 'outline_color': '#000000',
 'outline_width': 2,
 'align': 'center',
 'bg_image': '',
 'entry_animation': 'none',
 'exit_animation': 'none',
 'animation_duration': 300}
DEFAULT_SUBTITLE_WIN_SETTINGS = {'enabled': False,
 'obs_enabled': False,
 'obs_port': OBS_DEFAULT_PORT,
 'sentences': 1,
 'window_width': 1200,
 'line_spacing': 8,
 'bg_color': '#000000',
 'bg_opacity': 76,
 'bg_image': '',
 'border_radius': 8,
 'auto_hide_timeout': 5,
 'auto_hide_animation': 'fade',
 'auto_hide_duration': 300,
 'translation_length_threshold_1': 5,
 'translation_length_threshold_2': 35,
 'min_display_ms_short': 500,
 'min_display_ms_medium': 2000,
 'min_display_ms_long': 4000,
 'click_through': False,
 'window_x': None,
 'window_y': None,
 "lines": [dict(SUBTITLE_LINE_DEFAULTS),
           {**SUBTITLE_LINE_DEFAULTS, "type": "primary_translation", "font_size": 25, "color": "#FFD700"}]}
EXTRA_SUBTITLE_LINE_DEFAULTS = {**SUBTITLE_LINE_DEFAULTS, "type": "translation", "lang": "en"}


# Translation prompts and profiles.
PROMPT_PRESETS = {
    "default": (
    "Please translate the following {source_lang} text into {target_lang}, "
    "taking the provided background information into consideration. "
    "Note that you must ONLY output the translated result without any additional explanation."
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

HYMT_PROMPT = PROMPT_PRESETS["default"]

PROMPT_DEFAULTS = {
    OPENAI_PROFILE: PROMPT_PRESETS["default"],
    PLAMO_PROFILE: "",
    HYMT_PROFILE: HYMT_PROMPT,
}
