"""Compatibility migrations for legacy setting values."""

from livetranslate.translation.translator import translation_extra_body


def _remove_legacy_stream_options(settings):
    """Discard obsolete model output options during settings migration."""
    for model in settings.get("models", []):
        if isinstance(model, dict):
            model.pop("streaming", None)
            if isinstance(model.get("extra_body"), dict):
                body = translation_extra_body(model["extra_body"])
                if body:
                    model["extra_body"] = body
                else:
                    model.pop("extra_body", None)
