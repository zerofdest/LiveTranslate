"""PFML3 prompt assembly and language codes."""

# Accepted language codes and explicit aliases. Matching is case-insensitive.
LANGUAGE_ALIASES = {
    "ja": ("Japanese",),
    "en": ("English","en-us","en-GB","en-IN","en-CA"),
    "zh-hans": ("Simplified", "zh", "zh-cn"),
    "zh-hant": ("Traditional", "zh-tw", "zh-hk", "zh-tr"),
    "ko": ("Korean",),
    "ar": ("Arabic",),
    "de": ("German",),
    "es": ("Spanish",),
    "fr": ("French",),
    "id": ("Indonesian",),
    "it": ("Italian",),
    "nl": ("Dutch",),
    "ru": ("Russian",),
    "th": ("Thai",),
    "vi": ("Vietnamese",),
}
LANGUAGE_LOOKUP = {
    alias.casefold(): code
    for code, aliases in LANGUAGE_ALIASES.items()
    for alias in (code, *aliases)
}

TAG = "<|plamo:tag|>"
MSG = "<|plamo:msg|>"
KEY = "<|plamo:key|>"
VAL = "<|plamo:val|>"
INDEX = "<|plamo:index|>"
ITEM = "<|plamo:item|>"
BOS = "<|plamo:bos|>"
STOP_STRINGS = [TAG, BOS]
CONTROL_TOKENS = (TAG, MSG, KEY, VAL, INDEX, ITEM, BOS)

def sanitize(text: str) -> str:
    """Remove PFML3 control tokens outright from text fields."""
    for token in CONTROL_TOKENS:
        text = text.replace(token, "")
    return text


def normalize_language_code(value):
    """Return the canonical PFML3 language code, or None if unsupported."""
    if not isinstance(value, str):
        return None
    return LANGUAGE_LOOKUP.get(value.strip().casefold())


def normalize_source_language_code(value):
    """Allow the script detector's Greek/Polish source codes without adding targets.

    They are not advertised PLaMo target languages; translation quality is not
    guaranteed. Keep all existing canonical aliases (including zh -> zh-hans).
    """
    if isinstance(value, str) and value in ("el", "pl"):
        return value
    return normalize_language_code(value)


def build_pfml3_prompt(source, target_lang, *, source_lang=None, prompt="",
                       source_history="", glossary_index=None, omit_context=False):
    """Build BOS, dataset, context, optional glossary, input, and output."""
    target_lang = normalize_language_code(target_lang)
    if target_lang is None:
        raise ValueError("Missing or unsupported target language")
    source_lang = normalize_source_language_code(source_lang)

    bits = [BOS, TAG, "dataset", MSG, "translation"]
    # The locally saved description precedes verified source history.
    # An empty description or history contributes no separator.
    if not omit_context:
        context = "\n".join(part for part in
                            (sanitize(prompt), sanitize(source_history)) if part)
        bits.extend((TAG, "context", MSG, context))
    source = sanitize(source)
    matched = glossary_index.match(source) if glossary_index is not None else ()
    if matched:
        bits.extend((TAG, "glossary"))
        for item in matched:
            bits.extend((INDEX, sanitize(item["source"]), ITEM, sanitize(item["target"])))

    bits.extend((TAG, "input"))
    if source_lang is not None:
        bits.extend((KEY, "lang", VAL, source_lang))
    bits.extend((MSG, source))
    bits.extend((TAG, "output", KEY, "lang", VAL, target_lang, MSG))
    return "".join(bits)
