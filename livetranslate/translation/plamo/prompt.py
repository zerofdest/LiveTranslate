"""PFML3 prompt assembly and language codes."""

from livetranslate.config.languages import PLAMO_TARGET_CODES

# Greek and Polish are also emitted by ASR. They are source-only for PLaMo.
_SOURCE_CODES = (*PLAMO_TARGET_CODES, "el", "pl")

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


def normalize_source_language_code(value):
    """Map the ASR code to a PFML3 input tag. Omit the tag for auto or unsupported codes."""
    if value == "zh":
        return "zh-hans"
    return value if value in _SOURCE_CODES else None


def build_pfml3_prompt(source, target_lang, *, source_lang=None, prompt="",
                       source_history="", glossary_index=None, omit_context=False):
    """Build BOS, dataset, context, optional glossary, input, and output."""
    if target_lang not in PLAMO_TARGET_CODES:
        raise ValueError("Missing or unsupported target language")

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
    if (code := normalize_source_language_code(source_lang)) is not None:
        bits.extend((KEY, "lang", VAL, code))
    bits.extend((MSG, source))
    bits.extend((TAG, "output", KEY, "lang", VAL, target_lang, MSG))
    return "".join(bits)
