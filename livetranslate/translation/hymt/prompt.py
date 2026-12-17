"""Hy-MT3 raw prompt assembly and local matched glossary."""

import logging

from livetranslate.translation.plamo.glossary import (
    HYMT_SEPARATOR, load_matching_glossary, read_hymt_glossary,
)

log = logging.getLogger("LiveTranslate.TL")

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


def build_prompt(source_text, prompt, *, background_text="", glossary_file=None):
    source_text = sanitize(source_text)
    background_text = sanitize(background_text)
    sections = []
    if background_text:
        sections.append(f"[Background Information]\n{background_text}")
    if glossary_file:
        try:
            entries = read_hymt_glossary(glossary_file)
            matched = load_matching_glossary(source_text, [
                {"source": sanitize(item["source"]), "target": sanitize(item["target"])}
                for item in entries
            ])
            if matched:
                glossary_text = "\n".join(
                    f'{item["source"]}{HYMT_SEPARATOR}{item["target"]}' for item in matched)
                sections.append(f"Reference the following translations:\n{glossary_text}")
        except (OSError, ValueError, UnicodeError) as error:
            log.warning("Could not read Hy-MT3 glossary: %s", error)
    if prompt:
        sections.append(sanitize(prompt))
    sections.append(f"[Source Text]\n{source_text}")
    return BOS + USER + "\n\n".join(sections) + ASSISTANT
