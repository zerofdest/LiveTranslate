"""Bounded source-only context, owned by the managed Launcher gateway."""
from collections import deque
from threading import Lock

MAX_CONTEXT_TURNS = 20
MAX_SOURCE_RECORDS = MAX_CONTEXT_TURNS + 1


def normalize_source(text):
    """Represent one source on one line (including numeric sources)."""
    return " ".join(text.splitlines())


class SourceHistoryStore:
    """One store per launcher generation; concurrent gateway readers are safe."""

    def __init__(self):
        self._records = deque(maxlen=MAX_SOURCE_RECORDS)
        self._lock = Lock()
        self._last_id = 0
        self._last_text = None

    def record(self, segment_id, text):
        if type(segment_id) is not int or segment_id <= 0 or not isinstance(text, str):
            raise ValueError("Invalid history record")
        text = normalize_source(text)
        with self._lock:
            if segment_id == self._last_id and text == self._last_text:
                # An ACK may have been lost. Never append the same segment twice.
                return text
            if segment_id <= self._last_id:
                raise ValueError("Stale or conflicting history segment")
            self._records.append(text)
            self._last_id = segment_id
            self._last_text = text
        return text

    def snapshot(self):
        with self._lock:
            return tuple(self._records)

    def get_context(self, text, turns):
        """Use the caller's committed context limit; exclude the current source."""
        if type(turns) is not int or not 0 <= turns <= MAX_CONTEXT_TURNS:
            raise ValueError("Context count must be between 0 and 20")
        if not turns:
            return ""
        with self._lock:
            if not self._records or self._records[-1] != text:
                return ""
            records = tuple(self._records)
        return "\n".join(records[-turns-1:-1])

    def clear(self):
        with self._lock:
            self._records.clear()
            # IDs continue increasing when the GUI stops and starts capture.
            # Do not allow a delayed replay to repopulate cleared history.
            self._last_text = None
