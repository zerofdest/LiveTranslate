"""Bounded source-only context, owned by the managed Launcher gateway."""
from collections import deque
from threading import Lock

MAX_CONTEXT_TURNS = 20


def normalize_source(text):
    """Represent one source on one line (including numeric sources)."""
    return " ".join(text.splitlines())


class SourceHistoryStore:
    """One store per launcher generation; concurrent gateway readers are safe."""

    def __init__(self):
        self._records = deque(maxlen=MAX_CONTEXT_TURNS)
        self._lock = Lock()
        self._last_id = 0

    def record(self, segment_id, text):
        """Append a committed source exactly once, even if an ACK gets lost."""
        if type(segment_id) is not int or segment_id <= 0 or not isinstance(text, str):
            raise ValueError("Invalid history record")
        text = normalize_source(text)
        with self._lock:
            if segment_id == self._last_id and self._records and self._records[-1] == text:
                return text
            if segment_id <= self._last_id:
                raise ValueError("Stale or conflicting history segment")
            self._records.append(text)
            self._last_id = segment_id
        return text

    def snapshot(self):
        with self._lock:
            return tuple(self._records)

    def get_context(self, turns):
        """Use the latest committed sources without comparing the request text."""
        if type(turns) is not int or not 0 <= turns <= MAX_CONTEXT_TURNS:
            raise ValueError(f"Context count must be between 0 and {MAX_CONTEXT_TURNS}")
        if not turns:
            return ""
        return "\n".join(self.snapshot()[-turns:])

    def clear(self):
        # Keep the ID so a delayed retry cannot repopulate cleared history.
        with self._lock:
            self._records.clear()
