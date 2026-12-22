"""Disposable, startup-only cache for the overlay's static layout metrics.

Never resolves a font or enumerates font families to construct the cache key.
It cannot cache Qt's internal font database, glyphs or painting.
"""
import hashlib
import json
import os
import sys
from pathlib import Path

from PyQt6.QtCore import QSize, QT_VERSION_STR, PYQT_VERSION_STR, qVersion
from PyQt6.QtWidgets import QApplication

from livetranslate.i18n import get_lang
from livetranslate.paths import DATA_DIR, LOCALE_DIR
from livetranslate.storage.atomic import atomic_text

CACHE_FILE = DATA_DIR / "overlay_layout_cache.json"
_VERSION = 1


def _font_registry_stamp():
    """Registry metadata, not a font enumeration (Windows system/user fonts)."""
    if os.name != "nt":
        return None
    import winreg
    stamps = []
    for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        for suffix in ("Fonts", "FontSubstitutes", "FontLink\\SystemLink"):
            try:
                with winreg.OpenKey(hive, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion" + "\\" + suffix) as key:
                    stamps.append(winreg.QueryInfoKey(key)[2])
            except OSError:
                stamps.append(None)
    return stamps


def _environment_key(app):
    # Hash the actual implementation and locale so updates invalidate old hints.
    ui = Path(__file__).parent
    digest = hashlib.sha256()
    for path in (Path(__file__), ui / "widgets" / "drag_handle.py",
                 ui / "widgets" / "monitor_bar.py", ui / "overlay.py",
                 LOCALE_DIR / f"{get_lang()}.yaml"):
        digest.update(path.read_bytes())
    screens = [
        [screen.name(), screen.logicalDotsPerInchX(), screen.logicalDotsPerInchY(),
         screen.devicePixelRatio()] for screen in app.screens()
    ]
    return {
        "version": _VERSION, "source": digest.hexdigest(),
        "font": app.font().key(), "language": get_lang(),
        "qt": [QT_VERSION_STR, PYQT_VERSION_STR, qVersion()],
        "platform": [sys.platform, list(sys.getwindowsversion()) if os.name == "nt"
                     else [os.uname().sysname, os.uname().release, os.uname().machine], app.platformName()],
        "style": [app.style().objectName(), app.styleSheet()],
        "screens": screens, "primary": app.primaryScreen().name(),
        "font_registry": _font_registry_stamp(),
        "qt_env": {k: v for k, v in os.environ.items()
                   if k.startswith(("QT_FONT", "QT_SCALE", "QT_SCREEN", "QT_DPI", "QT_STYLE", "QT_QPA"))},
    }


class OverlayLayoutCache:
    def __init__(self, path=None):
        self.path = Path(CACHE_FILE if path is None else path)
        self.active = True
        self.key = None
        self.values = {}
        self.dirty = False
        self.hits = self.misses = 0
        try:
            self.key = _environment_key(QApplication.instance())
            if self.path.stat().st_size <= 128 * 1024:
                payload = json.loads(self.path.read_text(encoding="utf-8"))
                if payload["key"] == self.key and isinstance(payload["values"], dict):
                    self.values = payload["values"]
        except (OSError, ValueError, TypeError, KeyError, AttributeError):
            pass  # Missing/unreadable/stale cache must never block startup.

    def size(self, name, calculate):
        if not self.active:
            return calculate()
        raw = self.values.get(name)
        lower = 1 if name in ("header-full", "overlay-initial-minimum") else -1
        if (isinstance(raw, list) and len(raw) == 2
                and all(type(n) is int and lower <= n <= 32768 for n in raw)):
            self.hits += 1
            return QSize(*raw)
        self.misses += 1
        result = calculate()
        self.record(name, result)
        return result

    def record(self, name, size):
        if not self.active:
            return
        value = [size.width(), size.height()]
        if self.values.get(name) != value:
            self.values[name] = value
            self.dirty = True

    def finish(self):
        """Release cached hints before runtime contents/style/font can change."""
        self.active = False
        if self.dirty and self.key is not None:
            try:
                atomic_text(self.path, json.dumps(
                    {"key": self.key, "values": self.values}, ensure_ascii=False, indent=2))
            except OSError:
                pass


class CachedHintMixin:
    """Use previously measured hints only for this overlay's startup widgets."""

    def set_hint_cache(self, cache, role):
        self._hint_cache = cache
        self._hint_role = role

    def _cached_hint(self, kind, calculate):
        cache = getattr(self, "_hint_cache", None)
        if cache is None or not cache.active:
            return calculate()
        # Include actual text, requested font and stylesheet without resolving
        # its physical family. Combo boxes use a fixed minimum-contents policy.
        label = self.text() if hasattr(self, "text") else ""
        screen = self.screen()
        key = json.dumps([self._hint_role, kind, label, self.font().key(),
                          self.styleSheet(), screen.name(), screen.logicalDotsPerInchX(),
                          screen.logicalDotsPerInchY(), screen.devicePixelRatio()], ensure_ascii=False)
        return cache.size("widget:" + hashlib.sha256(key.encode("utf-8")).hexdigest(), calculate)

    def sizeHint(self):
        return self._cached_hint("preferred", super().sizeHint)

    def minimumSizeHint(self):
        return self._cached_hint("minimum", super().minimumSizeHint)
