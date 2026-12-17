"""Source-only history shared by the FIFO worker and gateway."""

import logging
from pathlib import Path

from livetranslate.paths import PLAMO_HISTORY_FILE as HISTORY_PATH
from livetranslate.storage.atomic import atomic_text as _atomic_text

log = logging.getLogger("LiveTranslate.PLaMo")


def normalize_source(text):
    """Represent an ASR result as exactly one physical line."""
    return " ".join(text.splitlines())


def reset_history(turns, path=HISTORY_PATH):
    _atomic_text(path, f"{int(turns)}\n")


def clear_history(path=HISTORY_PATH, *, context_turns=None):
    """Keep an existing valid count; create a header on activation if missing."""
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
            if not 0 <= turns <= 20:
                raise ValueError("Invalid context count")
        except (UnicodeError, ValueError):
            log.warning("PLaMo history has an invalid context count; clearing the file")
            header = "" if context_turns is None else f"{int(context_turns)}\n"
        else:
            header = header.rstrip("\r\n") + "\n"
        _atomic_text(path, header)
        return True
    except OSError as error:
        log.warning("Unable to clear PLaMo history: %s", error)
        return False


def record_source(text, turns, path=HISTORY_PATH):
    """Called once by the FIFO consumer, before any requests for this segment."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = normalize_source(text)
    header = f"{int(turns)}\n"
    try:
        with path.open(encoding="utf-8", newline="") as stream:
            previous_header = stream.readline()
            previous_body = stream.read() if previous_header != header else None
    except FileNotFoundError:
        previous_header, previous_body = "", ""
    if previous_header != header:
        # Preserve previous records if the user changed the context count.
        if previous_header and not previous_header.strip().isdigit():
            previous_body = ""
        _atomic_text(path, header + (previous_body or "") + text + "\n")
    else:
        with path.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(text + "\n")
    return text


def read_source_history(text, path=HISTORY_PATH):
    """Never use history unless the last complete source equals the request."""
    from collections import deque
    try:
        with Path(path).open(encoding="utf-8", newline="") as stream:
            turns = int(stream.readline().strip())
            if not 0 <= turns <= 20:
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
        log.warning("PLaMo history unavailable: %s", error)
        return ""
