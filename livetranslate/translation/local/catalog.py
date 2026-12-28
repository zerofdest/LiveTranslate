"""Compatibility import for the canonical pinned asset catalog."""

from livetranslate.assets import (
    Asset, model_asset, LLAMA_RELEASE_URL, LLAMA_EXECUTABLE, MIN_LLAMA_BUILD,
    LLAMA_PACKAGES, PLAMO_MODEL, PLAMO_08B_MODEL, PLAMO_8B_MODEL, PLAMO_MODELS,
    HYMT_18B_MODELS, HYMT_7B_MODELS, MODEL_ASSETS,
)

__all__ = [
    "Asset", "model_asset", "LLAMA_RELEASE_URL", "LLAMA_EXECUTABLE", "MIN_LLAMA_BUILD",
    "LLAMA_PACKAGES", "PLAMO_MODEL", "PLAMO_08B_MODEL", "PLAMO_8B_MODEL", "PLAMO_MODELS",
    "HYMT_18B_MODELS", "HYMT_7B_MODELS", "MODEL_ASSETS",
]
