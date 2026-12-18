"""Shared test setup. Native devices and external clients are never required."""
import os
import sys
from types import ModuleType

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

# WASAPI is Windows-only. On other platforms, permit importing the production
# audio/controller modules, but fail loudly if a test actually opens a device.
if sys.platform != "win32":
    try:
        import pyaudiowpatch  # noqa: F401 - probe the actual native import
    except ImportError:
        audio = ModuleType("pyaudiowpatch")

        def unavailable(*args, **kwargs):
            raise RuntimeError("Test must mock the WASAPI device boundary")

        audio.PyAudio = unavailable
        audio.paFloat32 = 1
        sys.modules["pyaudiowpatch"] = audio


@pytest.fixture(scope="session")
def qt():
    from PyQt6.QtWidgets import QApplication

    app = QApplication.instance() or QApplication([])
    app.setQuitOnLastWindowClosed(False)
    return app
