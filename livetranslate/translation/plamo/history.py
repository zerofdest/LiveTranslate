"""Compatibility import; both local gateways use the canonical source history."""
from livetranslate.translation.history import (
    MAX_CONTEXT_TURNS, MAX_SOURCE_RECORDS, normalize_source,
    clear_history, record_source, read_source_history,
)
