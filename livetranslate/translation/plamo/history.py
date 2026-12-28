"""Compatibility import for the canonical in-memory source history."""
from livetranslate.translation.history import (
    MAX_CONTEXT_TURNS, MAX_SOURCE_RECORDS, normalize_source, SourceHistoryStore,
)

__all__ = ["MAX_CONTEXT_TURNS", "MAX_SOURCE_RECORDS", "normalize_source", "SourceHistoryStore"]
