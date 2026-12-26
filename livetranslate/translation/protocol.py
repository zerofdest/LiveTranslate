"""Shared message format for translation HTTP requests."""

CHAT_COMPLETIONS_PATH = "/v1/chat/completions"
MODELS_PATH = "/v1/models"
LIVE_TRANSLATE_HEADER = "X-LiveTranslate-Client"
LIVE_TRANSLATE_CLIENT = "LiveTranslate"
EXTRA_TARGET_HEADER = "X-LiveTranslate-Target-Slot"
FLUSHER_API_KEY = "flusher"


def text_user_message(text):
    return {"role": "user", "content": [{"type": "text", "text": text}]}
