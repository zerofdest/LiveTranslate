"""Shared message format for translation HTTP requests."""

import logging

log = logging.getLogger("LiveTranslate.TL")

RESERVED_CHAT_FIELDS = frozenset({"messages", "stream", "stream_options"})
CHAT_COMPLETIONS_PATH = "/v1/chat/completions"
MODELS_PATH = "/v1/models"
LIVE_TRANSLATE_HEADER = "X-LiveTranslate-Client"
LIVE_TRANSLATE_CLIENT = "LiveTranslate"
SOURCE_LANGUAGE_HEADER = "X-LiveTranslate-Source-Language"
EXTRA_TARGET_HEADER = "X-LiveTranslate-Target-Slot"
FLUSHER_API_KEY = "flusher"
PLAMO_EMPTY_AFTER_RETRY = "PLaMo: empty translation after retry"


def text_user_message(text):
    return {"role": "user", "content": [{"type": "text", "text": text}]}


def usage_counts(usage, *, missing=0):
    """Count independently reported inputs/outputs. Totals and breakdowns overlap."""
    if not isinstance(usage, dict):
        return missing, missing

    def count(key, alias):
        value = usage.get(key, usage.get(alias))
        if value is None:
            return missing
        if type(value) is int and 0 <= value <= 2**53 - 1:
            return value
        log.warning("Ignoring invalid usage.%s", key)
        return missing

    return count("prompt_tokens", "input_tokens"), count("completion_tokens", "output_tokens")
