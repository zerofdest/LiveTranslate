"""Hy-MT3 raw prompt assembly and local matched glossary."""

from livetranslate.translation.glossary import HYMT_SEPARATOR
from livetranslate.translation.hymt.tokens import BOS, USER, ASSISTANT, EOS, CONTROL_TOKENS, sanitize


def build_prompt(source_text, prompt, *, background_text="", glossary_index=None):
    source_text = sanitize(source_text)
    background_text = sanitize(background_text)
    sections = []
    if background_text:
        sections.append(f"[Background Information]\n{background_text}")
    if glossary_index is not None:
        matched = glossary_index.match(source_text)
        if matched:
            glossary_text = "\n".join(
                f'{item["source"]}{HYMT_SEPARATOR}{item["target"]}' for item in matched)
            sections.append(f"Reference the following translations:\n{glossary_text}")
    if prompt:
        sections.append(sanitize(prompt))
    sections.append(f"[Source Text]\n{source_text}")
    return BOS + USER + "\n\n".join(sections) + ASSISTANT
