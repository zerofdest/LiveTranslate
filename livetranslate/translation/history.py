"""Source-only history shared by all managed local translation models."""

import logging
from collections import deque
from pathlib import Path

from livetranslate.paths import SOURCE_HISTORY_FILE as HISTORY_PATH
from livetranslate.storage.atomic import atomic_text as _atomic_text

log = logging.getLogger("LiveTranslate.SourceHistory")
MAX_CONTEXT_TURNS = 20
MAX_SOURCE_RECORDS = MAX_CONTEXT_TURNS + 1  # Include the current request.


def normalize_source(text):
    """Represent an ASR result as exactly one physical line."""
    return " ".join(text.splitlines())


def reset_history(turns, path=HISTORY_PATH):
    _atomic_text(path, f"{int(turns)}\n")


def clear_history(path=HISTORY_PATH, *, context_turns=None):
    """Clear sources; use the committed count when provided, otherwise retain the valid header."""
    path = Path(path)
    try:
        try:
            with path.open("rb") as stream:
                raw_header = stream.readline()
        except FileNotFoundError:
            if context_turns is None:
                return False
            reset_history(context_turns, path)
            return True

        try:
            header = raw_header.decode("utf-8")
            turns = int(header.strip())
            if not 0 <= turns <= MAX_CONTEXT_TURNS:
                raise ValueError("Invalid context count")
        except (UnicodeError, ValueError):
            log.warning("Source history has an invalid context count; clearing the file")
            header = "" if context_turns is None else f"{int(context_turns)}\n"
        else:
            header = f"{int(context_turns)}\n" if context_turns is not None else f"{turns}\n"
        _atomic_text(path, header)
        return True
    except OSError as error:
        log.warning("Unable to clear Source history: %s", error)
        return False


def record_source(text, turns, path=HISTORY_PATH):
    """Record once per FIFO segment; retain the latest 21 complete sources."""
    path = Path(path)
    text = normalize_source(text)
    header = f"{int(turns)}\n"
    recent = deque(maxlen=MAX_SOURCE_RECORDS)
    try:
        with path.open(encoding="utf-8", newline="") as stream:
            previous_header = stream.readline()
            if previous_header.strip().isdigit():
                # Preserve history across context-count changes and trim legacy files.
                recent.extend(line for line in stream if line.endswith("\n"))
    except FileNotFoundError:
        pass
    recent.append(text + "\n")
    _atomic_text(path, header + "".join(recent))
    return text


def read_source_history(text, path=HISTORY_PATH):
    """Never use history unless the last complete source equals the request."""
    try:
        with Path(path).open(encoding="utf-8", newline="") as stream:
            turns = int(stream.readline().strip())
            if not 0 <= turns <= MAX_CONTEXT_TURNS:
                raise ValueError("Context count must be between 0 and 20")
            if not turns:
                return ""
            recent = deque(maxlen=turns + 1)
            for line in stream:
                if not line.endswith("\n"):
                    return ""
                recent.append(line.removesuffix("\n").removesuffix("\r"))
            if not recent or recent[-1] != text:
                return ""
            recent.pop()
            return "\n".join(recent)
    except (OSError, UnicodeError, ValueError) as error:
        log.warning("Source history unavailable: %s", error)
        return ""
