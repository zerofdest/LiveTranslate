"""Source-only history shared across processes; policy lives in GatewaySettings."""
import logging
from collections import deque
from pathlib import Path

from livetranslate.paths import SOURCE_HISTORY_FILE as HISTORY_PATH
from livetranslate.storage.atomic import atomic_text as _atomic_text

log = logging.getLogger("LiveTranslate.SourceHistory")
MAX_CONTEXT_TURNS = 20
MAX_SOURCE_RECORDS = MAX_CONTEXT_TURNS + 1


def normalize_source(text):
    """Represent one source on one physical line (including numeric sources)."""
    return " ".join(text.splitlines())


def clear_history(path=HISTORY_PATH):
    """Reset history without reading it or writing any settings metadata."""
    try:
        _atomic_text(Path(path), "")
        return True
    except OSError as error:
        log.warning("Unable to clear Source history: %s", error)
        return False


def record_source(text, path=HISTORY_PATH):
    """Retain the latest 21 complete source records, even with context disabled."""
    path = Path(path)
    text = normalize_source(text)
    recent = deque(maxlen=MAX_SOURCE_RECORDS)
    try:
        with path.open(encoding="utf-8", newline="") as stream:
            recent.extend(line for line in stream if line.endswith("\n"))
    except FileNotFoundError:
        pass
    recent.append(text + "\n")
    _atomic_text(path, "".join(recent))
    return text


def read_source_history(text, turns, path=HISTORY_PATH):
    """Read source text only, using the request's committed context limit."""
    if type(turns) is not int or not 0 <= turns <= MAX_CONTEXT_TURNS:
        raise ValueError("Context count must be between 0 and 20")
    if not turns:
        return ""
    try:
        with Path(path).open(encoding="utf-8", newline="") as stream:
            recent = deque(maxlen=turns + 1)
            for line in stream:
                if not line.endswith("\n"):
                    return ""
                recent.append(line.removesuffix("\n").removesuffix("\r"))
            if not recent or recent[-1] != text:
                return ""
            recent.pop()
            return "\n".join(recent)
    except (OSError, UnicodeError) as error:
        log.warning("Source history unavailable: %s", error)
        return ""
