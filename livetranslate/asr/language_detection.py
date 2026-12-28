"""Conservative source-language overrides for recognized ASR text."""

import re
import unicodedata


_KANA = r"\u3040-\u309f\u30a0-\u30ff\uff66-\uff9f"
_HAN = r"\u4e00-\u9fff\uf900-\ufaff"
_KANA_CHAR = re.compile(f"[{_KANA}]")
_JAPANESE = re.compile(f"[{_KANA}{_HAN}]+")
_FULL_MATCHES = (
    ("zh", re.compile(f"[{_HAN}]+")),
    ("ko", re.compile(r"[\u1100-\u11ff\u3130-\u318f\uac00-\ud7af]+")),
    ("ar", re.compile(r"[\u0600-\u06ff]+")),
    ("el", re.compile(r"[\u0370-\u03ff]+")),
)
_ANY_MATCHES = (
    ("vi", re.compile(r"[\u01a0-\u01a1\u01af-\u01b0\u1ea0-\u1ef9]")),
    ("pl", re.compile(r"[\u0104-\u0105\u0106-\u0107\u0118-\u0119\u0141-\u0142"
                      r"\u0143-\u0144\u015a-\u015b\u0179-\u017a\u017b-\u017c]")),
)


def language_content(text: str) -> str:
    """Ignore Unicode whitespace and punctuation, but retain every other character."""
    return "".join(c for c in text
                   if not c.isspace() and not unicodedata.category(c).startswith("P"))


def detect_source_language(content: str) -> str | None:
    """Return the unique match for content from language_content(), or None.

    Do not guess from a partial script match (except for the specified Vietnamese
    and Polish markers), and never pick a winner if several languages match.
    The original text is not normalized or changed.
    """
    if not content:
        return None

    matches = [lang for lang, pattern in _FULL_MATCHES if pattern.fullmatch(content)]
    if _JAPANESE.fullmatch(content) and any(
            _KANA_CHAR.fullmatch(c) and unicodedata.category(c).startswith("L")
            for c in content):
        matches.append("ja")
    matches.extend(lang for lang, pattern in _ANY_MATCHES if pattern.search(content))
    return matches[0] if len(matches) == 1 else None
