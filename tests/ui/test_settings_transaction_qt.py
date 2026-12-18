"""Exercise actual Qt widget collection, close/hide and reopening when Qt is installed."""
import json
import os
from pathlib import Path
from livetranslate.paths import PACKAGE_DIR, RESOURCE_DIR
import tempfile
import unittest
from unittest.mock import Mock, patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
try:
    from PyQt6.QtTest import QTest
    from PyQt6.QtWidgets import QApplication
    from copy import deepcopy
    from livetranslate.config.defaults import STARTUP_CONFIG
    import livetranslate.ui.settings.panel as control_panel
    from livetranslate.config import settings as settings_store

    from livetranslate.translation.plamo.glossary import prepare_glossary_settings
except ImportError:
    QApplication = None


@unittest.skipIf(QApplication is None, "Qt or application dependencies unavailable")
class SettingsTransactionQtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.qt = QApplication.instance() or QApplication([])
        cls.qt.setQuitOnLastWindowClosed(False)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.settings = root / "user_settings.json"
        self.glossary = root / "glossary.json"
        self.settings.write_text("{}", encoding="utf-8")
        config = deepcopy(STARTUP_CONFIG)
        self.patches = [
            patch.object(control_panel, "SETTINGS_FILE", self.settings),
            patch.object(settings_store, "SETTINGS_FILE", self.settings),
            patch.object(control_panel, "GLOSSARY_JSON_PATH", self.glossary),
            patch.object(control_panel, "prepare_glossary_settings",
                         lambda local, previous, **kw: prepare_glossary_settings(local, previous, **kw)),
        ]
        for item in self.patches:
            item.start()
            self.addCleanup(item.stop)
        self.panel = control_panel.ControlPanel(config, saved_settings={})
        # These tests exercise transaction semantics, not local engine prerequisites.
        self.panel._crispasr_local.check_for_confirmation = lambda: self.panel._crispasr_confirmation_checked(True)
        self.addCleanup(self.panel.deleteLater)
        self.addCleanup(self.panel.close)
        self.panel.show()
        self.qt.processEvents()

    def test_glossary_shortcut_opens_source_without_switching_backend(self):
        from livetranslate.ui.settings import translation_local

        p = self.panel
        local = p._local_translation
        source = Path(self.temp.name) / "terms.md"
        source.write_text("source,target", encoding="utf-8")
        local._glossary_edit.setText(str(source))
        backend = p._translation_backend.currentData()
        before = p.get_settings()
        p._tabs.setCurrentIndex(0)

        with patch.object(translation_local, "QDesktopServices") as desktop:
            desktop.openUrl.return_value = True
            p.open_glossary()
            self.qt.processEvents()
            desktop.openUrl.assert_called_once()
            self.assertEqual(Path(desktop.openUrl.call_args.args[0].toLocalFile()), source)

        self.assertEqual(p._tabs.currentWidget(), p._translation_tab)
        self.assertTrue(local._glossary_section.isVisible())
        self.assertTrue(local._glossary_open.isVisible())
        self.assertEqual(p._translation_backend.currentData(), backend)
        self.assertEqual(p.get_settings(), before)
        self.assertEqual(self.settings.read_text(), "{}")

    def test_flusher_url_tracks_language_controls_and_draft_port(self):
        p = self.panel
        self.assertEqual(p._local_translation._flusher_url.text(),
                         "http://127.0.0.1:9999/translate?q=$q&sl=auto&tl=zh-hans")
        p._asr_lang.setCurrentIndex(p._asr_lang.findData("ja"))
        p.update_subtitle_target_language("zh-hant")
        p._local_translation._port.setValue(8123)
        self.assertEqual(p._local_translation._flusher_url.text(),
                         "http://127.0.0.1:8123/translate?q=$q&sl=ja&tl=zh-hant")
        p.sync_external_asr_language("en")
        self.assertEqual(p._local_translation._flusher_url.text(),
                         "http://127.0.0.1:8123/translate?q=$q&sl=en&tl=zh-hant")
        self.assertEqual(p.get_settings()["llama_cpp_local"]["port"], 9999)
        self.assertEqual(self.settings.read_text(), "{}")

    def test_close_and_reopen_restores_all_tabs_without_writing(self):
        p = self.panel
        before = p.get_settings()
        original_timeout = p._timeout_spin.value()
        original_prompt = p._prompt_edit.toPlainText()
        original_width = p._subtitle_widget._width_spin.value()
        original_font = p._orig_font_size.value()
        original_transcript = p._auto_save_transcript_cb.isChecked()
        original_ctx = p._local_translation._ctx_size.value()
        p._timeout_spin.setValue(original_timeout + 1)
        p._prompt_edit.setPlainText("Unsaved prompt")
        p._subtitle_widget._width_spin.setValue(original_width + 50)
        p._orig_font_size.setValue(original_font + 1)
        p._auto_save_transcript_cb.setChecked(not original_transcript)
        p._local_translation._ctx_size.setValue(original_ctx + 128)
        p._model_list.setCurrentRow(0)
        p._dup_model()
        active_signal = Mock()
        p.settings_changed.connect(active_signal)
        QTest.qWait(700)
        self.assertEqual(p.get_settings(), before)
        self.assertEqual(self.settings.read_text(), "{}")
        active_signal.assert_not_called()
        p.close()
        self.qt.processEvents()
        p.show()
        self.qt.processEvents()
        self.assertEqual(p._timeout_spin.value(), original_timeout)
        self.assertEqual(p._prompt_edit.toPlainText(), original_prompt)
        self.assertEqual(p._subtitle_widget._width_spin.value(), original_width)
        self.assertEqual(p._orig_font_size.value(), original_font)
        self.assertEqual(p._auto_save_transcript_cb.isChecked(), original_transcript)
        self.assertEqual(p._local_translation._ctx_size.value(), original_ctx)
        self.assertEqual(p._model_list.count(), len(before["models"]))

    def test_confirm_then_hide_unconfirmed_edits_preserves_last_confirm(self):
        p = self.panel
        value = p._timeout_spin.value() + 1
        p._timeout_spin.setValue(value)
        p._prompt_edit.setPlainText("Confirmed prompt")
        p._subtitle_widget._width_spin.setValue(1400)
        p._confirm_settings()
        self.qt.processEvents()
        saved = json.loads(self.settings.read_text(encoding="utf-8"))
        self.assertEqual(saved["timeout"], value)
        self.assertEqual(saved["subtitle_mode"]["window_width"], 1400)
        self.assertEqual(saved["translation_prompts"]["openai_compatible"], "Confirmed prompt")
        p.show()
        self.qt.processEvents()
        p._timeout_spin.setValue(value + 1)
        p.hide()
        self.qt.processEvents()
        p.show()
        self.qt.processEvents()
        self.assertEqual(p._timeout_spin.value(), value)
        self.assertEqual(json.loads(self.settings.read_text(encoding="utf-8")), saved)
