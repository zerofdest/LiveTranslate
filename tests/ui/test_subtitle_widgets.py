import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PyQt6.QtWidgets import QApplication
from livetranslate.ui.overlay import SubtitleOverlay
from livetranslate.ui.subtitle_window import SubtitleWindow


@pytest.fixture(scope="module")
def qt():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def windows(qt):
    overlay = SubtitleOverlay({})
    subtitle = SubtitleWindow()
    yield overlay, subtitle
    overlay.close()
    subtitle.close()
    qt.processEvents()


def test_final_result_updates_both_subtitle_windows(windows):
    overlay, subtitle = windows
    overlay.add_message(1, "12:00:00", "original", "en", 10)
    subtitle.update_text("original", {"zh-hans": "原文", "": "原文"})
    assert len(overlay._messages) == len(subtitle._sentences) == 1


def test_monitor_displays_server_vad_status(windows):
    overlay, _ = windows
    monitor = overlay._monitor
    for status, value in (("SPEECH", 100), ("SILENCE", 0), ("WAITING", 0)):
        overlay.update_monitor(0.1, status)
        assert not monitor._vad_bar.isHidden()
        assert monitor._vad_bar.value() == value
        assert monitor._vad_bar.format() == status
    overlay.update_monitor(0.0, None)
    assert monitor._vad_bar.isHidden()
