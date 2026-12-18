"""Regression tests for the independent UI language catalogs."""
import os
import unittest

from livetranslate.config.defaults import DEFAULT_TARGET_LANGUAGE
from livetranslate.i18n import (
    SOURCE_LANGUAGES, TARGET_LANGUAGES, PLAMO_TARGET_LANGUAGES,
    source_language_selection, target_language_selection, target_languages_for_model,
)
from livetranslate.translation.local.config import LOCAL_BACKEND, local_model_config
from livetranslate.translation.local.catalog import PLAMO_MODELS, HYMT_18B_MODELS, HYMT_7B_MODELS


def codes(catalog):
    return tuple(code for code, _ in catalog)


class LanguageCatalogTests(unittest.TestCase):
    def test_source_languages(self):
        self.assertEqual(set(codes(SOURCE_LANGUAGES)), set(
            "auto en ja zh ko vi fr de es pt it nl pl el ar".split()
        ))
        self.assertEqual(len(SOURCE_LANGUAGES), 15)
        self.assertEqual(source_language_selection("zh-TW"), "auto")
        self.assertEqual(source_language_selection("ja-JP"), "auto")
        self.assertEqual(source_language_selection("ru"), "auto")

    def test_full_target_languages(self):
        self.assertEqual(codes(TARGET_LANGUAGES), tuple(
            "zh-hans zh-hant en ja ko fr de it es pt ru pl cs nl uk ar fa tr he hi "
            "bn ur gu ta te mr vi th ms id tl km my".split()
        ))
        self.assertEqual(dict(TARGET_LANGUAGES)["zh-hans"], "简体中文")
        self.assertEqual(dict(TARGET_LANGUAGES)["zh-hant"], "繁體中文")

    def test_all_plamo_variants_and_hymt_variants(self):
        expected = tuple("ja en zh-hans zh-hant ko ar de es fr id it nl ru th vi".split())
        self.assertEqual(codes(PLAMO_TARGET_LANGUAGES), expected)
        for model in PLAMO_MODELS:
            config = local_model_config({LOCAL_BACKEND: {"model": model}})
            self.assertEqual(codes(target_languages_for_model(config)), expected)
        for model in (*HYMT_18B_MODELS, *HYMT_7B_MODELS):
            config = local_model_config({LOCAL_BACKEND: {"model": model}})
            self.assertEqual(target_languages_for_model(config), TARGET_LANGUAGES)
        self.assertEqual(target_languages_for_model({"model": "plamo-3-translate-8b"}), PLAMO_TARGET_LANGUAGES)
        self.assertEqual(target_languages_for_model({"model": "other-model"}), TARGET_LANGUAGES)

    def test_target_selection(self):
        model = {"prompt_profile": "plamo3"}
        self.assertEqual(target_language_selection("zh"), DEFAULT_TARGET_LANGUAGE)
        self.assertEqual(target_language_selection("zh-TW", model), DEFAULT_TARGET_LANGUAGE)
        self.assertEqual(target_language_selection("ja", model), "ja")
        self.assertEqual(target_language_selection("fa"), "fa")
        self.assertEqual(target_language_selection("fa", model), DEFAULT_TARGET_LANGUAGE)


class LanguageWidgetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        try:
            from PyQt6.QtWidgets import QApplication
        except ImportError as error:
            raise unittest.SkipTest("PyQt6 is unavailable") from error
        cls.qt = QApplication.instance() or QApplication([])

    @staticmethod
    def combo_codes(combo):
        return tuple(combo.itemData(i) for i in range(combo.count()))

    def test_overlay_rebuild_preserves_supported_selection(self):
        from livetranslate.ui.widgets.drag_handle import DragHandle

        handle = DragHandle()
        full = {"name": "Hy-MT3", "model": "hymt", "prompt_profile": "hymt3"}
        plamo = {"name": "PLaMo", "model": "plamo", "prompt_profile": "plamo3"}
        events = []
        handle.target_language_changed.connect(events.append)
        try:
            self.assertEqual(self.combo_codes(handle._source_lang), codes(SOURCE_LANGUAGES))
            handle.set_models([full, plamo], 0)
            self.assertEqual(self.combo_codes(handle._target_lang), codes(TARGET_LANGUAGES))
            handle.set_target_language("zh-hant")
            handle._model_combo.setCurrentIndex(1)
            self.assertEqual(self.combo_codes(handle._target_lang), codes(PLAMO_TARGET_LANGUAGES))
            self.assertEqual(handle._target_lang.currentData(), "zh-hant")
            self.assertEqual(events, [])
            handle._model_combo.setCurrentIndex(0)
            handle.set_target_language("fa")
            handle._model_combo.setCurrentIndex(1)
            self.assertEqual(handle._target_lang.currentData(), DEFAULT_TARGET_LANGUAGE)
            self.assertEqual(events, [DEFAULT_TARGET_LANGUAGE])
            handle.set_models([full, plamo], 0)
            self.assertEqual(self.combo_codes(handle._target_lang), codes(TARGET_LANGUAGES))
        finally:
            handle.close()

    def test_subtitle_editor_uses_model_catalog(self):
        from livetranslate.ui.settings.subtitle import LineEditDialog

        for model in (None, {"prompt_profile": "plamo3"}):
            dialog = LineEditDialog({"type": "translation", "lang": "zh-hant"}, model=model)
            try:
                self.assertEqual(
                    self.combo_codes(dialog._lang_combo), codes(target_languages_for_model(model))
                )
                self.assertEqual(dialog._lang_combo.currentData(), "zh-hant")
            finally:
                dialog.close()

    def test_primary_subtitle_line_language_is_locked(self):
        from livetranslate.ui.settings.subtitle import LineEditDialog, SubtitleSettingsWidget
        from livetranslate.subtitles.lines import PRIMARY_TRANSLATION
        from livetranslate.ui.subtitle_window import DEFAULT_SUBTITLE_WIN_SETTINGS

        widget = SubtitleSettingsWidget(target_language="zh-hant")
        dialog = LineEditDialog(
            DEFAULT_SUBTITLE_WIN_SETTINGS["lines"][1],
            target_language="zh-hant",
        )
        try:
            self.assertEqual(widget._lines_list.count(), 2)
            self.assertIn("(zh-hant)", widget._lines_list.item(1).text())
            widget.set_target_language("en")
            self.assertIn("(en)", widget._lines_list.item(1).text())
            self.assertEqual(dialog._type_combo.currentData(), PRIMARY_TRANSLATION)
            self.assertEqual(dialog._lang_combo.currentData(), "zh-hant")
            self.assertFalse(dialog._lang_combo.isEnabled())
            self.assertNotIn("lang", dialog.get_config())
        finally:
            dialog.close()
            widget.close()
