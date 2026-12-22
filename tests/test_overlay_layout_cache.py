"""Persistent startup hints preserve layout and never become runtime constraints."""
import json

import pytest
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QLabel
from PyQt6 import sip

from livetranslate.i18n import get_lang, set_lang
from livetranslate.ui.layout_cache import OverlayLayoutCache
from livetranslate.ui.overlay import SubtitleOverlay


def _geometry(overlay, qt):
    overlay.show()
    overlay.finish_startup_layout()
    qt.processEvents()
    handle = overlay._handle
    title = next(label for label in handle.findChildren(QLabel)
                 if "LiveTranslate" in label.text())
    assert title.width() >= title.minimumSizeHint().width()
    assert handle._action_buttons["quit"].geometry().right() < handle.width()
    return (overlay.minimumWidth(), handle.height())


def _dispose(overlay):
    overlay._pos_save_timer.stop()
    overlay.close()
    sip.delete(overlay)


@pytest.mark.parametrize("lang", ["en", "zh", "zh_TW", "ja"])
def test_warm_layout_matches_uncached_and_runtime_mode(qt, tmp_path, lang):
    old_lang = get_lang()
    set_lang(lang)
    path = tmp_path / "metrics.json"
    overlays = []
    try:
        baseline = SubtitleOverlay()
        overlays.append(baseline)
        baseline.resize(baseline.minimumWidth(), baseline.minimumHeight())
        expected = _geometry(baseline, qt)
        cold = OverlayLayoutCache(path)
        first = SubtitleOverlay(metrics=cold)
        overlays.append(first)
        first.resize(first.minimumWidth(), first.minimumHeight())
        assert _geometry(first, qt) == expected
        assert cold.misses > 0 and path.is_file() and not cold.active
        before = path.read_bytes()

        warm = OverlayLayoutCache(path)
        second = SubtitleOverlay(metrics=warm)
        overlays.append(second)
        assert warm.hits >= 2 and warm.misses == 0
        second.resize(second.minimumWidth(), second.minimumHeight())
        assert _geometry(second, qt) == expected
        assert warm.misses == 0 and not warm.active
        assert path.read_bytes() == before

        # Runtime mode changes must use real Qt measurements and must not
        # overwrite the full startup cache with compact dimensions.
        for overlay in (baseline, second):
            overlay._handle._apply_mode("compact")
        assert second._handle.height() == baseline._handle.height()
        assert second._handle.height() < expected[1]
        for overlay in (baseline, second):
            overlay._handle._apply_mode("full")
        assert second._handle.height() == baseline._handle.height()
        assert path.read_bytes() == before
    finally:
        for overlay in overlays:
            _dispose(overlay)
        set_lang(old_lang)


def test_cache_invalidates_on_font_language_and_invalid_file(qt, tmp_path):
    old_font, old_lang = qt.font(), get_lang()
    path = tmp_path / "metrics.json"

    def build():
        cache = OverlayLayoutCache(path)
        overlay = SubtitleOverlay(metrics=cache)
        try:
            _geometry(overlay, qt)
        finally:
            _dispose(overlay)
        return cache

    try:
        set_lang("en")
        assert build().misses > 0
        assert build().misses == 0
        qt.setFont(QFont("Some Other Requested Font", 12))
        assert build().misses > 0
        assert build().misses == 0
        set_lang("ja")
        assert build().misses > 0
        path.write_text("{broken")
        assert build().misses > 0
        payload = json.loads(path.read_text())
        payload["values"]["header-full"] = ["invalid", 80]
        path.write_text(json.dumps(payload))
        assert build().misses > 0
    finally:
        qt.setFont(old_font)
        set_lang(old_lang)
