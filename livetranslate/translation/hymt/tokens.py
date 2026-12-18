"""Hy-MT3 control tokens and input sanitization."""

BOS = "<｜hy_begin▁of▁sentence｜>"
USER = "<｜hy_User｜>"
ASSISTANT = "<｜hy_Assistant｜>"
EOS = "<｜hy_end▁of▁sentence｜>"
CONTROL_TOKENS = (BOS, USER, ASSISTANT, EOS)


def sanitize(text):
    """Keep model control tokens out of ordinary input fields."""
    for token in CONTROL_TOKENS:
        text = text.replace(token, "")
    return text
