"""Read-only catalogs for the Vue editor. Never include credentials or native handles."""
import os

from livetranslate.asr.local_settings import (
    asr_models_for_language_group, MAX_SPEECH_MIN_S, PERIODIC_MAX_SPEECH_MIN_S,
)
from livetranslate.config import defaults
from livetranslate.config.languages import (
    PLAMO_TARGET_LANGUAGES, SOURCE_LANGUAGES, TARGET_LANGUAGES,
)
from livetranslate.i18n import UI_LANGUAGES, get_lang
from livetranslate.paths import APP_DIR, CHANGELOG_DIR, CRISPASR_DIR, LLAMA_DIR, MODEL_DIR
from livetranslate.assets import (
    ASR_MODELS, CRISPASR_PACKAGES, CRISPASR_RELEASE_URL, VAD_DEFAULT, VAD_MODELS,
    CRISPASR_CUDA, LLAMA_CUDA, LLAMA_PACKAGES, LLAMA_RELEASE_URL, MODEL_ASSETS, PLAMO_MODELS,
)
from livetranslate.translation.history import MAX_CONTEXT_TURNS
from livetranslate.translation.local.config import HYMT_GATEWAY_PORT_ENV, sampling_key
from livetranslate.translation.protocol import CHAT_COMPLETIONS_PATH, FLUSHER_API_KEY

ASSETS = {
    "crispasr_cuda": {"CUDA 13": CRISPASR_CUDA[:3], **{a.filename: a for a in CRISPASR_CUDA[3:]}},
    "llama_cuda": {a.filename: a for a in LLAMA_CUDA},
    "crispasr": {item.filename: item for item in CRISPASR_PACKAGES},
    "llama": {item.filename: item for item in LLAMA_PACKAGES},
    "asr": ASR_MODELS,
    "vad": VAD_MODELS,
    "translation": MODEL_ASSETS,
}
FOLDERS = {
    "crispasr_cuda": CRISPASR_DIR, "llama_cuda": LLAMA_DIR,
    "asr": MODEL_DIR, "vad": MODEL_DIR, "translation": MODEL_DIR,
    "crispasr": CRISPASR_DIR, "llama": LLAMA_DIR,
}
RELEASES = {"crispasr": CRISPASR_RELEASE_URL, "llama": LLAMA_RELEASE_URL}
BENCHMARK = "https://github.com/zerofdest/LiveTranslate/tree/CrispASR/docs/benchmark"
FLUSHER = "https://github.com/ys-j/YoutubeLiveChatFlusher"


def _changelog():
    for locale in dict.fromkeys((get_lang(), "en")):
        try:
            return (CHANGELOG_DIR / f"{locale}.md").read_text(encoding="utf-8")
        except OSError:
            continue
    return ""


def _asset_metadata(item):
    if isinstance(item, tuple):
        components = [_asset_metadata(asset) for asset in item]
        return {
            "filename": " + ".join(asset["filename"] for asset in components),
            "size": " + ".join(asset["size"] for asset in components if asset["size"]),
            "url": "",
            "components": components,
        }
    return {"filename": item.filename, "size": item.size, "url": item.url}


def metadata(*, editing=True):
    """Only static settings catalogs. Hardware and font probes are requested lazily."""
    common = {
        "sources": list(SOURCE_LANGUAGES),
        "targets": list(TARGET_LANGUAGES),
        "plamoTargets": list(PLAMO_TARGET_LANGUAGES),
        "uiLanguages": list(UI_LANGUAGES),
        "asrModels": list(ASR_MODELS),
        "vadModel": VAD_DEFAULT,
        "haasModel": defaults.HAAS_ASR_MODEL,
        "translationModels": list(MODEL_ASSETS),
        "plamoModels": sorted(PLAMO_MODELS),
        "folders": {key: str(path) for key, path in FOLDERS.items()},
    }
    if not editing:
        return common
    return {
        **common,
        "asrTiming": {
            "periodicIntervalStepMs": defaults.PERIODIC_INTERVAL_STEP_MS,
            "maxSpeechMinS": MAX_SPEECH_MIN_S,
            "periodicMaxSpeechMinS": PERIODIC_MAX_SPEECH_MIN_S,
        },
        "languageModels": {
            group: list(asr_models_for_language_group(group))
            for group in defaults.DEFAULT_ASR_LANGUAGE_MODELS
        },
        "assets": {
            group: {
                key: _asset_metadata(item)
                for key, item in catalog.items()
            }
            for group, catalog in ASSETS.items()
        },
        "root": str(APP_DIR),
        "releases": RELEASES,
        "samplingKeys": {model: sampling_key(model) for model in MODEL_ASSETS},
        "hyOptions": defaults.HY_MT_OPTIONS,
        "plamoOptions": defaults.PLAMO_OPTIONS,
        "apiDefaults": defaults.API_MODEL_DEFAULTS,
        "maxContextTurns": MAX_CONTEXT_TURNS,
        "overrideDefaults": defaults.API_OVERRIDE_DEFAULTS,
        "promptDefaults": defaults.PROMPT_DEFAULTS,
        "promptPresets": defaults.PROMPT_PRESETS,
        "stylePresets": defaults.STYLE_PRESETS,
        "subtitleDefaults": defaults.DEFAULT_SUBTITLE_WIN_SETTINGS,
        "extraLine": defaults.EXTRA_SUBTITLE_LINE_DEFAULTS,
        "hyPort": os.environ.get(HYMT_GATEWAY_PORT_ENV),
        "chatPath": CHAT_COMPLETIONS_PATH,
        "flusherKey": FLUSHER_API_KEY,
        "flusherUrl": FLUSHER,
        "benchmarkUrl": BENCHMARK,
        "changelog": _changelog(),
    }
