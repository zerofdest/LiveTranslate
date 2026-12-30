"""Conservative source-language overrides for recognized ASR text."""

import re
import unicodedata


_KANA = r"\u3040-\u309f\u30a0-\u30ff\uff66-\uff9f"
_HAN = r"\u4e00-\u9fff\uf900-\ufaff"
_KANA_CHAR = re.compile(f"[{_KANA}]")
_JAPANESE = re.compile(f"[{_KANA}{_HAN}0-9]+")
_FULL_MATCHES = (
    ("zh", re.compile(f"[{_HAN}0-9]+")),
    ("ko", re.compile(r"[\u1100-\u11ff\u3130-\u318f\uac00-\ud7af0-9]+")),
    ("ar", re.compile(r"[\u0600-\u06ff0-9]+")),
    ("el", re.compile(r"[\u0370-\u03ff0-9]+")),
)


def language_content(text: str) -> str:
    """Ignore Unicode whitespace and punctuation, but retain every other character."""
    return "".join(c for c in text
                   if not c.isspace() and not unicodedata.category(c).startswith("P"))


def detect_source_language(content: str) -> str | None:
    """Return the unique match for content from language_content(), or None.

    Allow ASCII digits alongside each supported script. Digits alone are
    ambiguous; never pick a winner if several languages match.
    The original text is not normalized or changed.
    """
    if not content:
        return None

    matches = [lang for lang, pattern in _FULL_MATCHES if pattern.fullmatch(content)]
    if _JAPANESE.fullmatch(content) and any(
            _KANA_CHAR.fullmatch(c) and unicodedata.category(c).startswith("L")
            for c in content):
        matches.append("ja")
    return matches[0] if len(matches) == 1 else None
