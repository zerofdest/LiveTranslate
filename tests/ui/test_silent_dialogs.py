"""Coverage for silent alert routing, overwrite safety, and modal results."""

import ast
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from livetranslate.paths import PACKAGE_DIR


class SilentRoutingTests(unittest.TestCase):
    def test_no_native_message_box_or_explicit_sound_calls(self):
        for path in PACKAGE_DIR.rglob("*.py"):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom):
                    self.assertNotIn("QMessageBox", [name.name for name in node.names], str(path))
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                    self.assertNotIn(node.func.attr, {
                        "showMessage", "beep", "MessageBeep", "PlaySound",
                    }, str(path))

    def test_export_overwrite_uses_silent_question(self):
        from livetranslate.ui import overlay as module
        from unittest.mock import patch
        buttons = module.SilentMessageBox.StandardButton
        with tempfile.TemporaryDirectory() as directory:
            existing = Path(directory) / "existing.txt"
            existing.write_text("original", encoding="utf-8")
            chooser = Mock(side_effect=[(str(existing), ""), ("", "")])
            question = Mock(return_value=buttons.No)
            overlay = SimpleNamespace(_messages={
                1: SimpleNamespace(_timestamp="00:00", _original="new", _translated=""),
            })
            with patch.object(module.QFileDialog, "getSaveFileName", chooser), \
                 patch.object(module.SilentMessageBox, "question", question):
                module.SubtitleOverlay.export_messages(overlay, "original")
                self.assertEqual(existing.read_text(encoding="utf-8"), "original")
                self.assertEqual(chooser.call_count, 2)
                question.assert_called_once()
                self.assertEqual(question.call_args.args[-1], buttons.No)
                chooser.side_effect = [(str(existing), "")]
                question.return_value = buttons.Yes
                module.SubtitleOverlay.export_messages(overlay, "original")
                self.assertEqual(existing.read_text(encoding="utf-8"), "[00:00] new\n")


os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
try:
    from PyQt6.QtCore import QTimer, Qt
    from PyQt6.QtTest import QTest
    from PyQt6.QtWidgets import QApplication, QDialog, QStyle
    from livetranslate.ui.message_box import SilentMessageBox
except ImportError:
    QApplication = None


@unittest.skipIf(QApplication is None, "PyQt6 unavailable")
class SilentDialogQtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.app.setQuitOnLastWindowClosed(False)

    def make_question(self):
        buttons = SilentMessageBox.StandardButton
        return SilentMessageBox(None, "Confirm", "Replace file?",
                                QStyle.StandardPixmap.SP_MessageBoxQuestion,
                                buttons.Yes | buttons.No, buttons.No)

    def test_question_yes_and_no_are_preserved(self):
        for name in ("Yes", "No"):
            box = self.make_question()
            button = getattr(box.StandardButton, name)
            QTimer.singleShot(0, box._buttons.button(button).click)
            self.assertEqual(box.exec(), button.value)
            box.deleteLater()

    def test_escape_and_close_never_return_yes(self):
        for action in ("escape", "close"):
            box = self.make_question()
            if action == "escape":
                QTimer.singleShot(0, lambda: QTest.keyClick(box, Qt.Key.Key_Escape))
            else:
                QTimer.singleShot(0, box.close)
            self.assertEqual(box.exec(), box.StandardButton.No.value)
            box.deleteLater()

    def test_default_no_is_preserved(self):
        box = self.make_question()
        self.assertTrue(box._buttons.button(box.StandardButton.No).isDefault())
        box.deleteLater()

    def test_modal_warning_keeps_plain_error_text(self):
        message = "Could not open the glossary file.\nI:\\models\\<terms>.txt"
        button = SilentMessageBox.StandardButton.Ok
        box = SilentMessageBox(None, "Open", message,
                               QStyle.StandardPixmap.SP_MessageBoxWarning, button)
        self.assertIsInstance(box, QDialog)
        self.assertEqual(box._message.toPlainText(), message)
        QTimer.singleShot(0, box._buttons.button(button).click)
        self.assertEqual(box.exec(), button.value)
        box.deleteLater()

    def test_static_wrapper_returns_standard_button(self):
        def click():
            box = self.app.activeModalWidget()
            box._buttons.button(box.StandardButton.No).click()

        QTimer.singleShot(0, click)
        self.assertEqual(SilentMessageBox.question(None, "Confirm", "Overwrite?"),
                         SilentMessageBox.StandardButton.No)
