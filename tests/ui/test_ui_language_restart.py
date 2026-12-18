"""Headless regression tests for transactional Settings and restart behavior."""

import ast
from copy import deepcopy
import logging
import os
from pathlib import Path
from livetranslate.paths import PACKAGE_DIR, RESOURCE_DIR
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from livetranslate.asr.local_settings import CRISPASR_SETTINGS, asr_restart_key
from livetranslate.translation.local.config import LOCAL_BACKEND, local_model_config, server_command
from livetranslate.translation.local.catalog import PLAMO_MODEL, PLAMO_8B_MODEL, HYMT_18B_MODELS
from livetranslate.translation.plamo.glossary import (
    prepare_glossary_settings, glossary_format, glossary_needs_update,
)


class SettingsTransactionTests(unittest.TestCase):
    def setUp(self):
        source = PACKAGE_DIR / "ui/settings/panel.py"
        self.tree = ast.parse(source.read_text(encoding="utf-8"))
        cls = next(node for node in self.tree.body
                   if isinstance(node, ast.ClassDef) and node.name == "ControlPanel")
        names = {
            "_confirm_settings", "_crispasr_confirmation_checked", "_local_confirmation_checked", "_commit_confirmed_settings",
            "_update_glossary", "_stage_reset_positions", "_discard_draft", "_apply_settings",
            "_on_subtitle_settings_changed", "_on_prompt_text_changed", "_dup_model", "_remove_model",
            "_collect_draft_settings", "get_settings", "get_active_model", "_active_model_for",
        }
        methods = [node for node in cls.body if isinstance(node, ast.FunctionDef) and node.name in names]
        self.assertEqual({method.name for method in methods}, names)
        test_class = ast.ClassDef(name="TestPanel", bases=[], keywords=[], body=methods, decorator_list=[])
        from livetranslate.config.settings import _merge_draft_changes
        from livetranslate.translation.plamo.glossary import _restore_glossary_file
        helpers = []
        self.saved = []
        self.save_ok = True

        def save(settings):
            if self.save_ok:
                self.saved.append(deepcopy(settings))
            return self.save_ok

        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.glossary = self.root / "glossary.json"

        def prepare(local, previous, *, output=None, force=False):
            return prepare_glossary_settings(local, previous, output, force=force)

        self.warning = Mock()
        self.information = Mock()
        namespace = {
            "deepcopy": deepcopy, "os": os, "tempfile": tempfile, "GLOSSARY_JSON_PATH": self.glossary,
            "HYMT_GLOSSARY_PATH": self.root / "Hy-MT3_glossary.txt",
            "glossary_format": glossary_format, "glossary_needs_update": glossary_needs_update,
            "_merge_draft_changes": _merge_draft_changes, "_restore_glossary_file": _restore_glossary_file,
            "server_command": server_command, "local_model_config": local_model_config,
            "LOCAL_BACKEND": LOCAL_BACKEND, "CRISPASR_SETTINGS": CRISPASR_SETTINGS, "asr_restart_key": asr_restart_key, "OPENAI_PROFILE": "openai_compatible",
            "target_language_selection": lambda lang, model: lang,
            "_save_settings": save, "prepare_glossary_settings": prepare,
            "SilentMessageBox": SimpleNamespace(warning=self.warning, information=self.information),
            "t": lambda key: key, "log": logging.getLogger(__name__),
        }
        exec(compile(ast.fix_missing_locations(ast.Module(
            body=helpers + [test_class], type_ignores=[]
        )), str(source), "exec"), namespace)
        self.panel = panel = namespace["TestPanel"]()
        panel._config = {"translation": {"target_language": "zh-hant"}}
        panel._current_settings = {
            "ui_lang": "en", "translation_backend": "openai_compatible",
            "translation_prompts": {"openai_compatible": "old prompt", "plamo3": "", "hymt3": "old"},
            LOCAL_BACKEND: {"model": PLAMO_MODEL, "port": 8123, "glossary_path": ""},
            "models": [{"name": "one", "model": "one"}, {"name": "two", "model": "two"}],
            "active_model": 0, "target_language": "zh-hant", "asr_language": "ja",
            "timeout": 5, "style": {"font_size": 30}, "auto_save_transcript": True,
            "subtitle_mode": {"window_width": 1000, "window_x": 20, "lines": [{"font_size": 25}]},
        }
        panel._startup_server_command = server_command(panel._current_settings)
        panel._startup_ui_lang = "en"
        panel._draft_settings = deepcopy(panel._current_settings)
        panel._draft_baseline = deepcopy(panel._current_settings)
        panel._confirmation_pending = panel._glossary_update_pending = panel._reset_positions_pending = False
        panel._reload_draft = False
        panel._translation_backend = Mock()
        panel._translation_backend.currentData.return_value = "openai_compatible"
        panel._local_translation = Mock()
        panel._local_translation.get_settings.return_value = deepcopy(panel._current_settings[LOCAL_BACKEND])
        panel._ui_lang_combo = Mock()
        panel._ui_lang_combo.currentData.return_value = "en"
        panel._tabs = Mock()
        panel._confirm_button = Mock()
        panel._subtitle_widget = Mock()
        panel._subtitle_widget.get_settings.return_value = deepcopy(panel._current_settings["subtitle_mode"])
        panel._get_asr_lang_code = Mock(return_value="ja")
        panel._crispasr_local = Mock()
        panel._crispasr_local.get_settings.return_value = {}
        panel._crispasr_local.check_for_confirmation.side_effect = lambda: panel._crispasr_confirmation_checked(True)
        panel._audio_device = Mock()
        panel._audio_device.currentIndex.return_value = 1
        panel._mic_device = Mock()
        panel._mic_device.currentIndex.return_value = 0
        panel._timeout_spin = Mock()
        panel._timeout_spin.value.return_value = 5
        panel._style_preset = Mock()
        panel._collect_style = Mock(return_value={"font_size": 30})
        panel._auto_save_transcript_cb = Mock()
        panel._auto_save_transcript_cb.isChecked.return_value = True
        panel._prompt_profile = "openai_compatible"
        panel._prompt_edit = Mock()
        panel._sync_prompt_preset = Mock()
        panel._model_list = Mock()
        panel._model_list.currentRow.return_value = 0
        panel._refresh_model_list = Mock()
        panel._emit_models_list_changed = Mock()
        panel.model_changed = Mock()
        panel.settings_changed = Mock()
        panel.subtitle_settings_changed = Mock()
        panel.restart_requested = Mock()
        panel.reset_positions = Mock()
        panel.hide = Mock(side_effect=panel._discard_draft)
        panel.windowTitle = Mock(return_value="Settings")
        panel._collect_draft_settings()
        panel._current_settings = deepcopy(panel._draft_settings)
        panel._draft_baseline = deepcopy(panel._draft_settings)
        panel._startup_asr_key = asr_restart_key(panel._current_settings)

    def local_backend(self):
        p = self.panel
        p._current_settings["translation_backend"] = LOCAL_BACKEND
        p._draft_settings["translation_backend"] = LOCAL_BACKEND
        p._draft_baseline["translation_backend"] = LOCAL_BACKEND
        p._startup_server_command = server_command(p._current_settings)
        p._translation_backend.currentData.return_value = LOCAL_BACKEND

    def confirm_local(self):
        self.panel._confirm_settings()
        self.panel._local_confirmation_checked(True)

    def test_unconfirmed_edits_do_not_publish_and_discard(self):
        p = self.panel
        before = p.get_settings()
        p._ui_lang_combo.currentData.return_value = "ja"
        p._get_asr_lang_code.return_value = "en"
        p._timeout_spin.value.return_value = 30
        p._collect_style.return_value = {"font_size": 40}
        p._auto_save_transcript_cb.isChecked.return_value = False
        p._prompt_edit.toPlainText.return_value = "new prompt"
        p._on_prompt_text_changed()
        p._dup_model()
        p._subtitle_widget.get_settings.return_value = {"window_width": 1500, "lines": [{"font_size": 60}]}
        p._on_subtitle_settings_changed(p._subtitle_widget.get_settings())
        p._local_translation.get_settings.return_value = {"model": PLAMO_8B_MODEL}
        p._stage_reset_positions()
        p._update_glossary("terms.txt")
        p._collect_draft_settings()
        self.assertNotEqual(p._draft_settings, before)
        self.assertEqual(p.get_settings(), before)
        self.assertEqual(p.get_active_model(), before["models"][0])
        self.assertEqual(self.saved, [])
        p._discard_draft()
        self.assertEqual(p._draft_settings, before)
        self.assertTrue(p._reload_draft)
        self.assertFalse(p._glossary_update_pending)
        self.assertFalse(p._reset_positions_pending)
        p._subtitle_widget._debounce_timer.stop.assert_called()
        p.settings_changed.emit.assert_not_called()
        p.model_changed.emit.assert_not_called()
        p.subtitle_settings_changed.emit.assert_not_called()
        p.reset_positions.emit.assert_not_called()
        self.assertFalse(self.glossary.exists())

    def test_confirm_applies_all_changes_and_updates_baseline(self):
        p = self.panel
        p._timeout_spin.value.return_value = 30
        p._auto_save_transcript_cb.isChecked.return_value = False
        p._collect_style.return_value = {"font_size": 40}
        p._prompt_edit.toPlainText.return_value = "new prompt"
        p._on_prompt_text_changed()
        p._dup_model()
        p._subtitle_widget.get_settings.return_value = {"window_width": 1600, "lines": [{"font_size": 45}]}
        p._stage_reset_positions()
        p._confirm_settings()
        committed = p.get_settings()
        self.assertEqual(committed["asr_language"], "ja")
        self.assertEqual(committed["timeout"], 30)
        self.assertFalse(committed["auto_save_transcript"])
        self.assertEqual(committed["style"]["font_size"], 40)
        self.assertEqual(committed["subtitle_mode"]["window_width"], 1600)
        self.assertEqual(committed["translation_prompts"]["openai_compatible"], "new prompt")
        self.assertEqual(len(committed["models"]), 3)
        self.assertEqual(self.saved, [committed])
        p.settings_changed.emit.assert_called_once_with(committed)
        p.subtitle_settings_changed.emit.assert_called_once_with(committed["subtitle_mode"])
        p.model_changed.emit.assert_called_once()
        p.reset_positions.emit.assert_called_once()
        self.assertEqual(p._draft_settings, committed)
        p.restart_requested.emit.assert_not_called()

    def test_asr_source_language_change_applies_without_restart(self):
        p = self.panel
        p._get_asr_lang_code.return_value = "en"
        p._confirm_settings()
        self.assertEqual(self.saved[-1]["asr_language"], "en")
        p.restart_requested.emit.assert_not_called()
        p.settings_changed.emit.assert_called_once_with(p.get_settings())

    def test_asr_runtime_parameter_change_applies_without_restart(self):
        p = self.panel
        p._crispasr_local.get_settings.return_value = {"vad_threshold": 0.75}
        p._confirm_settings()
        self.assertEqual(self.saved[-1][CRISPASR_SETTINGS]["vad_threshold"], 0.75)
        p.restart_requested.emit.assert_not_called()
        p.settings_changed.emit.assert_called_once_with(p.get_settings())

    def test_max_speech_change_applies_without_restart(self):
        p = self.panel
        p._crispasr_local.get_settings.return_value = {"max_speech": 6.5}
        p._confirm_settings()
        self.assertEqual(self.saved[-1][CRISPASR_SETTINGS]["max_speech"], 6.5)
        p.restart_requested.emit.assert_not_called()
        p.settings_changed.emit.assert_called_once_with(p.get_settings())

    def test_other_vad_parameters_apply_without_restart(self):
        p = self.panel
        p._crispasr_local.get_settings.return_value = {
            "neg_threshold": .25, "vad_min_silence_duration_ms": 250}
        p._confirm_settings()
        p.restart_requested.emit.assert_not_called()
        p.settings_changed.emit.assert_called_once_with(p.get_settings())

    def test_asr_model_change_still_restarts(self):
        p = self.panel
        p._crispasr_local.get_settings.return_value = {"asr_model": "haas-ja-v1.0"}
        p._confirm_settings()
        p.restart_requested.emit.assert_called_once_with()
        p.settings_changed.emit.assert_not_called()

    def test_legacy_host_removed_without_restart_for_local_models(self):
        from livetranslate.translation.local.catalog import HYMT_18B_MODELS
        for model in (PLAMO_MODEL, HYMT_18B_MODELS[0]):
            with self.subTest(model=model):
                self.setUp()
                self.local_backend()
                p = self.panel
                for settings in (p._current_settings, p._draft_settings, p._draft_baseline):
                    settings[LOCAL_BACKEND].update(model=model, host="0.0.0.0")
                p._startup_server_command = server_command(p._current_settings)
                p._local_translation.get_settings.return_value = {"model": model}
                self.confirm_local()
                p.restart_requested.emit.assert_not_called()
                self.assertNotIn("host", self.saved[-1][LOCAL_BACKEND])

    def test_asr_parameter_and_llama_model_changes_restart_once(self):
        self.local_backend()
        p = self.panel
        p._crispasr_local.get_settings.return_value = {"asr_model": "haas-ja-v1.0"}
        p._local_translation.get_settings.return_value["model"] = PLAMO_8B_MODEL
        self.confirm_local()
        self.assertEqual(self.saved[-1][CRISPASR_SETTINGS]["asr_model"], "haas-ja-v1.0")
        p.restart_requested.emit.assert_called_once_with()

    def test_asr_parameter_save_failure_does_not_restart(self):
        p = self.panel
        self.save_ok = False
        p._crispasr_local.get_settings.return_value = {"vad_min_silence_duration_ms": 250}
        p._confirm_settings()
        self.assertEqual(self.saved, [])
        p.restart_requested.emit.assert_not_called()

    def test_external_updates_do_not_persist_draft_or_get_overwritten(self):
        p = self.panel
        p._subtitle_widget.get_settings.return_value = {"window_width": 1200, "window_x": 20, "lines": [{"font_size": 25}]}
        p._current_settings["subtitle_mode"]["window_x"] = 300
        p._current_settings["target_language"] = "en"
        p._timeout_spin.value.return_value = 20
        self.assertEqual(p.get_settings()["timeout"], 5)
        p._confirm_settings()
        self.assertEqual(p.get_settings()["subtitle_mode"]["window_x"], 300)
        self.assertEqual(p.get_settings()["subtitle_mode"]["window_width"], 1200)
        self.assertEqual(p.get_settings()["target_language"], "en")

    def test_get_settings_is_deep_copy(self):
        p = self.panel
        snapshot = p.get_settings()
        snapshot["models"][0]["name"] = "changed"
        snapshot["subtitle_mode"]["lines"][0]["font_size"] = 99
        self.assertEqual(p.get_settings()["models"][0]["name"], "one")
        self.assertEqual(p.get_settings()["subtitle_mode"]["lines"][0]["font_size"], 25)

    def test_confirm_language_change_restarts(self):
        p = self.panel
        p._ui_lang_combo.currentData.return_value = "zh_TW"
        p._confirm_settings()
        self.assertEqual(p.get_settings()["ui_lang"], "zh_TW")
        p.restart_requested.emit.assert_called_once_with()
        p.hide.assert_not_called()

    def test_confirm_no_change_does_not_restart(self):
        self.panel._confirm_settings()
        self.panel.restart_requested.emit.assert_not_called()
        self.panel.hide.assert_called_once_with()

    def test_save_failure_preserves_settings_and_glossary(self):
        p = self.panel
        before = p.get_settings()
        source = self.root / "terms.txt"
        source.write_text("a,b\n", encoding="utf-8")
        self.glossary.write_text("old JSON", encoding="utf-8")
        p._local_translation.get_settings.return_value["glossary_path"] = str(source)
        self.save_ok = False
        p._ui_lang_combo.currentData.return_value = "ja"
        p._confirm_settings()
        self.assertEqual(p.get_settings(), before)
        self.assertEqual(self.glossary.read_text(), "old JSON")
        p.settings_changed.emit.assert_not_called()
        p.restart_requested.emit.assert_not_called()
        self.warning.assert_called_once()

    def test_pending_local_validation_cannot_commit_after_close(self):
        self.local_backend()
        p = self.panel
        p._local_translation.get_settings.return_value["model"] = PLAMO_8B_MODEL
        p._confirm_settings()
        p._local_translation.check_for_confirmation.assert_called_once()
        self.assertEqual(self.saved, [])
        p._discard_draft()
        p._local_confirmation_checked(True)
        self.assertEqual(self.saved, [])
        p.restart_requested.emit.assert_not_called()
        p._local_translation.cancel_confirmation.assert_called_once()

    def test_local_confirmation_restarts_once_for_both_changes(self):
        self.local_backend()
        p = self.panel
        p._local_translation.get_settings.return_value["model"] = PLAMO_8B_MODEL
        p._ui_lang_combo.currentData.return_value = "ja"
        self.confirm_local()
        self.assertEqual(self.saved[-1]["ui_lang"], "ja")
        self.assertEqual(self.saved[-1][LOCAL_BACKEND]["model"], PLAMO_8B_MODEL)
        p.restart_requested.emit.assert_called_once_with()

    def test_glossary_update_only_compiles_on_confirm(self):
        self.local_backend()
        p = self.panel
        source = self.root / "terms.txt"
        source.write_text("a,b\n", encoding="utf-8")
        p._local_translation.get_settings.return_value["glossary_path"] = str(source)
        p._update_glossary(str(source))
        self.assertFalse(self.glossary.exists())
        self.assertEqual(self.saved, [])
        self.confirm_local()
        first = self.saved[-1][LOCAL_BACKEND]
        self.assertTrue(first["glossary_enabled"])
        self.assertIn('"target": "b"', self.glossary.read_text())
        p.restart_requested.emit.assert_not_called()
        source.write_text("a,c\n", encoding="utf-8")
        p._draft_baseline = deepcopy(p.get_settings())
        p._draft_settings = deepcopy(p.get_settings())
        p._local_translation.get_settings.return_value = deepcopy(first)
        p._update_glossary(str(source))
        self.assertIn('"target": "b"', self.glossary.read_text())
        self.confirm_local()
        second = self.saved[-1][LOCAL_BACKEND]
        self.assertNotEqual(first["glossary_revision"], second["glossary_revision"])
        self.assertIn('"target": "c"', self.glossary.read_text())

    def test_switch_to_hymt_compiles_only_on_confirm_and_rolls_back_on_failure(self):
        self.local_backend()
        p = self.panel
        source = self.root / "terms.txt"
        source.write_text("a,b\n", encoding="utf-8")
        p._local_translation.get_settings.return_value["glossary_path"] = str(source)
        self.confirm_local()
        first = self.saved[-1][LOCAL_BACKEND]
        self.assertEqual(first["glossary_format"], "plamo3")
        compiled = self.root / "Hy-MT3_glossary.txt"
        compiled.write_text("old glossary\n", encoding="utf-8")
        p._draft_baseline = deepcopy(p.get_settings())
        p._draft_settings = deepcopy(p.get_settings())
        p._local_translation.get_settings.return_value = dict(first, model=HYMT_18B_MODELS[0])
        p._update_glossary(str(source))
        self.assertEqual(compiled.read_text(), "old glossary\n")
        self.save_ok = False
        self.confirm_local()
        self.assertEqual(compiled.read_text(), "old glossary\n")
        self.assertEqual(p.get_settings()[LOCAL_BACKEND], first)
        self.save_ok = True
        self.confirm_local()
        self.assertEqual(compiled.read_text(), "a translates to b\n")
        self.assertEqual(self.saved[-1][LOCAL_BACKEND]["glossary_format"], "hymt3")
        self.assertEqual(self.saved[-1][LOCAL_BACKEND]["glossary_path"], str(source))
        self.assertEqual(p.get_settings()[LOCAL_BACKEND]["model"], HYMT_18B_MODELS[0])

    def test_invalid_glossary_only_disables_on_confirm(self):
        p = self.panel
        source = self.root / "invalid.txt"
        source.write_text("bad", encoding="utf-8")
        p._local_translation.get_settings.return_value["glossary_path"] = str(source)
        p._update_glossary(str(source))
        self.warning.assert_not_called()
        self.assertEqual(self.saved, [])
        p._confirm_settings()
        self.assertFalse(self.saved[-1][LOCAL_BACKEND]["glossary_enabled"])
        self.assertIn("Glossary line 1", self.warning.call_args.args[2])

    def test_no_unconfirmed_save_path_remains_in_control_panel(self):
        cls = next(node for node in self.tree.body
                   if isinstance(node, ast.ClassDef) and node.name == "ControlPanel")
        writers = {method.name for method in cls.body if isinstance(method, ast.FunctionDef)
                   and any(isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                           and node.func.id == "_save_settings" for node in ast.walk(method))}
        self.assertEqual(writers, {"_commit_confirmed_settings"})


if __name__ == "__main__":
    unittest.main()
