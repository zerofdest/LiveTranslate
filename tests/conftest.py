"""Shared Qt application for tests that exercise the real widgets."""
import os

import pytest


@pytest.fixture(scope="session")
def qt():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PyQt6.QtWidgets import QApplication

    return QApplication.instance() or QApplication([])
