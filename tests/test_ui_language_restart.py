"""Headless regression tests for confirmation and UI-language restart behavior."""

import ast
from pathlib import Path
from types import SimpleNamespace
import unittest
import tempfile
from unittest.mock import Mock

from llama_config import LOCAL_BACKEND, server_command
from llama_downloads import PLAMO_MODEL, PLAMO_8B_MODEL
from plamo_bridge import prepare_glossary_settings


class UILanguageRestartTests(unittest.TestCase):
    def setUp(self):
        # Test the actual confirmation methods without Windows audio or Qt.
        source = Path(__file__).resolve().parents[1] / "control_panel.py"
        tree = ast.parse(source.read_text(encoding="utf-8"))
        panel_class = next(
            node for node in tree.body
            if isinstance(node, ast.ClassDef) and node.name == "ControlPanel"
        )
        names = {
            "_do_auto_save", "_confirm_settings",
            "_local_confirmation_checked", "_commit_confirmed_settings", "_update_glossary",
        }
        methods = [
            node for node in panel_class.body
            if isinstance(node, ast.FunctionDef) and node.name in names
        ]
        self.assertEqual({method.name for method in methods}, names)
        self.assertNotIn("_on_ui_lang_changed", {getattr(node, "name", None) for node in panel_class.body})
        test_class = ast.ClassDef(
            name="TestPanel", bases=[], keywords=[], body=methods, decorator_list=[]
        )
        self.saved = []
        self.save_ok = True

        def save(settings):
            self.saved.append(dict(settings))
            return self.save_ok

        self.warning = Mock()
        self.information = Mock()
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        def prepare(local, previous, *, force=False):
            return prepare_glossary_settings(local, previous, self.root / "glossary.json", force=force)

        namespace = {
            "server_command": server_command,
            "LOCAL_BACKEND": LOCAL_BACKEND,
            "_save_settings": save,
            "prepare_glossary_settings": prepare,
            "QMessageBox": SimpleNamespace(warning=self.warning, information=self.information),
            "t": lambda key: key,
        }
        exec(compile(ast.fix_missing_locations(ast.Module(
            body=[test_class], type_ignores=[]
        )), str(source), "exec"), namespace)
        self.panel = panel = namespace["TestPanel"]()
        panel._current_settings = {
            "ui_lang": "en",
            "translation_backend": "openai_compatible",
            LOCAL_BACKEND: {"model": PLAMO_MODEL},
        }
        panel._startup_server_command = server_command(panel._current_settings)
        panel._startup_ui_lang = "en"
        panel._ui_lang_combo = Mock()
        panel._ui_lang_combo.currentData.return_value = "en"
        panel._translation_backend = Mock()
        panel._translation_backend.currentData.return_value = "openai_compatible"
        panel._local_translation = Mock()
        panel._local_translation.get_settings.return_value = {"model": PLAMO_MODEL}
        panel._save_timer = Mock()
        panel._prompt_debounce = Mock()
        panel._prompt_debounce.isActive.return_value = False
        panel._apply_settings = Mock()
        panel._confirm_button = Mock()
        panel.get_active_model = Mock(return_value=None)
        panel.model_changed = Mock()
        panel.restart_requested = Mock()
        panel.hide = Mock()
        panel.windowTitle = Mock(return_value="Settings")

    def test_pending_language_not_saved_by_auto_save(self):
        p = self.panel
        p._ui_lang_combo.currentData.return_value = "ja"
        p._do_auto_save()
        self.assertEqual(self.saved[-1]["ui_lang"], "en")
        self.assertEqual(p._current_settings["ui_lang"], "en")
        p.restart_requested.emit.assert_not_called()

    def test_confirm_language_change_restarts(self):
        p = self.panel
        p._ui_lang_combo.currentData.return_value = "zh_TW"
        p._confirm_settings()
        self.assertEqual(self.saved[-1]["ui_lang"], "zh_TW")
        self.assertEqual(p._current_settings["ui_lang"], "zh_TW")
        p.restart_requested.emit.assert_called_once_with()
        p.hide.assert_not_called()

    def test_confirm_no_change_does_not_restart(self):
        self.panel._confirm_settings()
        self.panel.restart_requested.emit.assert_not_called()
        self.panel.hide.assert_called_once_with()

    def test_save_failure_does_not_restart(self):
        p = self.panel
        self.save_ok = False
        p._ui_lang_combo.currentData.return_value = "ja"
        p._confirm_settings()
        p.restart_requested.emit.assert_not_called()
        self.assertEqual(p._current_settings["ui_lang"], "en")
        self.warning.assert_called_once()

    def test_local_confirmation_restarts_once_for_both_changes(self):
        p = self.panel
        p._current_settings["translation_backend"] = LOCAL_BACKEND
        p._startup_server_command = server_command(p._current_settings)
        p._translation_backend.currentData.return_value = LOCAL_BACKEND
        p._local_translation.get_settings.return_value = {"model": PLAMO_8B_MODEL}
        p._ui_lang_combo.currentData.return_value = "ja"
        p._confirm_settings()
        p._local_translation.check_for_confirmation.assert_called_once_with()
        p.restart_requested.emit.assert_not_called()
        self.assertEqual(self.saved, [])
        p._local_confirmation_checked(False)
        self.assertEqual(self.saved, [])
        p._local_confirmation_checked(True)
        p.restart_requested.emit.assert_called_once_with()
        self.assertEqual(self.saved[-1]["ui_lang"], "ja")
        self.assertEqual(self.saved[-1][LOCAL_BACKEND]["model"], PLAMO_8B_MODEL)

    def test_local_language_only_change_restarts(self):
        p = self.panel
        p._current_settings["translation_backend"] = LOCAL_BACKEND
        p._startup_server_command = server_command(p._current_settings)
        p._translation_backend.currentData.return_value = LOCAL_BACKEND
        p._ui_lang_combo.currentData.return_value = "ja"
        p._local_confirmation_checked(True)
        self.assertEqual(server_command(self.saved[-1]), p._startup_server_command)
        self.assertEqual(self.saved[-1]["ui_lang"], "ja")
        p.restart_requested.emit.assert_called_once_with()

    def test_local_model_change_still_restarts_without_language_change(self):
        p = self.panel
        p._current_settings["translation_backend"] = LOCAL_BACKEND
        p._startup_server_command = server_command(p._current_settings)
        p._translation_backend.currentData.return_value = LOCAL_BACKEND
        p._local_translation.get_settings.return_value = {"model": PLAMO_8B_MODEL}
        p._local_confirmation_checked(True)
        self.assertEqual(self.saved[-1]["ui_lang"], "en")
        p.restart_requested.emit.assert_called_once_with()


    def test_update_glossary_saves_only_glossary_without_restart(self):
        p = self.panel
        p._current_settings["translation_backend"] = LOCAL_BACKEND
        p._current_settings[LOCAL_BACKEND]["port"] = 8123
        p._local_translation.get_settings.return_value = {"model": PLAMO_8B_MODEL, "port": 9999}
        p._ui_lang_combo.currentData.return_value = "ja"
        source = self.root / "terms.txt"
        source.write_text("a,b\n", encoding="utf-8")
        p._update_glossary(str(source))
        first = self.saved[-1][LOCAL_BACKEND]
        self.assertTrue(first["glossary_enabled"])
        self.assertEqual(first["port"], 8123)
        self.assertEqual(first["model"], PLAMO_MODEL)
        self.assertEqual(self.saved[-1]["ui_lang"], "en")
        source.write_text("a,c\n", encoding="utf-8")
        p._update_glossary(str(source))
        second = self.saved[-1][LOCAL_BACKEND]
        self.assertNotEqual(first["glossary_revision"], second["glossary_revision"])
        self.assertIn('"target": "c"', (self.root / "glossary.json").read_text())
        self.assertEqual(self.information.call_count, 2)
        p.restart_requested.emit.assert_not_called()
        p.model_changed.emit.assert_not_called()
        p._apply_settings.assert_not_called()

    def test_update_invalid_glossary_disables_and_reports_error(self):
        p = self.panel
        source = self.root / "invalid.txt"
        source.write_text("bad", encoding="utf-8")
        p._update_glossary(str(source))
        self.assertFalse(self.saved[-1][LOCAL_BACKEND]["glossary_enabled"])
        self.assertIn("Glossary line 1", self.warning.call_args.args[2])
        self.information.assert_not_called()
        p.restart_requested.emit.assert_not_called()


if __name__ == "__main__":
    unittest.main()
