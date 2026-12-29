"""Atomic publication of local state files."""

import os
import tempfile
from pathlib import Path


def atomic_text(path, content, *, before_replace=None):
    """Publish UTF-8 without newline conversion."""
    atomic_bytes(path, content.encode("utf-8"), before_replace=before_replace)


def atomic_bytes(path, content, *, before_replace=None):
    """Publish complete files, including replacements on Windows."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(content)
        if before_replace is not None:
            before_replace(path)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
