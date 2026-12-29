"""Read-only catalogs for the Vue editor. Never include credentials or native handles."""
import os

from livetranslate.asr.local_settings import (
    ASR_MODELS, CRISPASR_PACKAGES, CRISPASR_RELEASE_URL, VAD_DEFAULT, VAD_MODELS,
    asr_models_for_language_group, MAX_SPEECH_MIN_S, PERIODIC_MAX_SPEECH_MIN_S,
)
from livetranslate.config import defaults
from livetranslate.config.languages import (
    PLAMO_TARGET_LANGUAGES, SOURCE_LANGUAGES, TARGET_LANGUAGES,
)
from livetranslate.i18n import UI_LANGUAGES, get_lang
from livetranslate.paths import APP_DIR, CHANGELOG_DIR, CRISPASR_DIR, DEFAULT_LLAMA_DIR, MODEL_DIR
from livetranslate.assets import (
    CRISPASR_CUDA, LLAMA_CUDA, LLAMA_PACKAGES, LLAMA_RELEASE_URL, MODEL_ASSETS, PLAMO_MODELS,
)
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
    "crispasr_cuda": CRISPASR_DIR, "llama_cuda": DEFAULT_LLAMA_DIR,
    "asr": MODEL_DIR, "vad": MODEL_DIR, "translation": MODEL_DIR,
    "crispasr": CRISPASR_DIR, "llama": DEFAULT_LLAMA_DIR,
}
RELEASES = {"crispasr": CRISPASR_RELEASE_URL, "llama": LLAMA_RELEASE_URL}
BENCHMARK = "https://github.com/zerofdest/LiveTranslate/tree/CrispASR/docs/benchmark"
FLUSHER = "https://github.com/ys-j/YoutubeLiveChatFlusher"


def _changelog():
    for locale in (get_lang(), "en"):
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


def metadata():
    """Only static settings catalogs. Hardware and font probes are requested lazily."""
    return {
        "sources": list(SOURCE_LANGUAGES),
        "targets": list(TARGET_LANGUAGES),
        "plamoTargets": list(PLAMO_TARGET_LANGUAGES),
        "uiLanguages": list(UI_LANGUAGES),
        "asrModels": list(ASR_MODELS),
        "haasModel": defaults.HAAS_ASR_MODEL,
        "vadModel": VAD_DEFAULT,
        "vadModels": [VAD_DEFAULT],
        "asrTiming": {
            "frameMs": defaults.ASR_VAD_FRAME_MS,
            "periodicIntervalStepMs": defaults.PERIODIC_INTERVAL_STEP_MS,
            "maxSpeechMinS": MAX_SPEECH_MIN_S,
            "periodicMaxSpeechMinS": PERIODIC_MAX_SPEECH_MIN_S,
        },
        "translationModels": list(MODEL_ASSETS),
        "plamoModels": sorted(PLAMO_MODELS),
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
        "folders": {key: str(path) for key, path in FOLDERS.items()},
        "releases": RELEASES,
        "samplingKeys": {model: sampling_key(model) for model in MODEL_ASSETS},
        "hyOptions": defaults.HY_MT_OPTIONS,
        "plamoOptions": defaults.PLAMO_OPTIONS,
        "apiDefaults": defaults.API_MODEL_DEFAULTS,
        "overrideDefaults": defaults.API_OVERRIDE_DEFAULTS,
        "promptDefaults": defaults.PROMPT_DEFAULTS,
        "promptPresets": defaults.PROMPT_PRESETS,
        "stylePresets": defaults.STYLE_PRESETS,
        "subtitleDefaults": defaults.DEFAULT_SUBTITLE_WIN_SETTINGS,
        "lineDefaults": defaults.SUBTITLE_LINE_DEFAULTS,
        "extraLine": defaults.EXTRA_SUBTITLE_LINE_DEFAULTS,
        "hyPort": os.environ.get(HYMT_GATEWAY_PORT_ENV),
        "chatPath": CHAT_COMPLETIONS_PATH,
        "flusherKey": FLUSHER_API_KEY,
        "flusherUrl": FLUSHER,
        "benchmarkUrl": BENCHMARK,
        "changelog": _changelog(),
    }
