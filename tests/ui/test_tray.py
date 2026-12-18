"""Regression tests for tray window toggles and silent notifications."""

import os
import unittest
from unittest.mock import Mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
try:
    from PyQt6.QtWidgets import QApplication, QMenu, QSystemTrayIcon, QWidget
    from PyQt6.QtCore import Qt
    from livetranslate.ui.tray import WindowVisibilityAction, SilentTrayNotifications
except ImportError:
    QApplication = None


@unittest.skipIf(QApplication is None, "PyQt6 unavailable")
class TrayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.app.setQuitOnLastWindowClosed(False)

    def setUp(self):
        self.menu = QMenu()
        self.window = QWidget()
        self.action = WindowVisibilityAction("Show Settings", self.window, self.menu)
        self.menu.addAction(self.action)
        self.addCleanup(self.menu.deleteLater)
        self.addCleanup(self.window.deleteLater)
        self.addCleanup(self.window.close)

    def test_tray_toggles_window_and_checkmark(self):
        self.assertFalse(self.action.isChecked())
        self.action.trigger()
        self.assertTrue(self.window.isVisible())
        self.assertTrue(self.action.isChecked())
        self.action.trigger()
        self.assertFalse(self.window.isVisible())
        self.assertFalse(self.action.isChecked())

    def test_external_show_hide_and_close_update_checkmark(self):
        self.window.show()
        self.assertTrue(self.action.isChecked())
        self.window.hide()
        self.assertFalse(self.action.isChecked())
        self.action.toggle_window()
        self.assertTrue(self.action.isChecked())
        self.window.close()
        self.assertFalse(self.action.isChecked())

    def test_minimize_preserves_open_state(self):
        self.action.trigger()
        self.window.showMinimized()
        self.menu.aboutToShow.emit()
        self.assertTrue(self.action.isChecked())
        self.action.trigger()
        self.assertFalse(self.action.isChecked())
        self.action.trigger()
        self.assertTrue(self.action.isChecked())
        self.assertFalse(self.window.isMinimized())

    def test_notifications_are_silent_and_queued(self):
        tray = QSystemTrayIcon()
        tray.showMessage = Mock()
        popup = SilentTrayNotifications(tray)
        self.addCleanup(popup._popup.close)
        self.addCleanup(popup._timer.stop)
        popup.show_message("LiveTranslate", "Overlay hidden.", 3000)
        popup.show_message("LiveTranslate", "Memory warning.", 10000, warning=True)
        self.app.processEvents()
        self.assertTrue(popup._popup.isVisible())
        self.assertTrue(popup._popup.testAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating))
        self.assertEqual(popup._message.text(), "Overlay hidden.")
        self.assertEqual(popup._timer.interval(), 3000)
        popup._dismiss()
        self.assertEqual(popup._message.text(), "Memory warning.")
        self.assertEqual(popup._timer.interval(), 10000)
        popup._dismiss()
        self.assertFalse(popup._popup.isVisible())
        tray.showMessage.assert_not_called()


if __name__ == "__main__":
    unittest.main()
