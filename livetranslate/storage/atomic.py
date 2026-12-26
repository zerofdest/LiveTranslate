"""Atomic publication of local state files."""

import os
import tempfile
from pathlib import Path


def atomic_text(path, content, *, before_replace=None):
    """Publish complete UTF-8 files, including replacements on Windows."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(content)
        if before_replace is not None:
            before_replace(path)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
