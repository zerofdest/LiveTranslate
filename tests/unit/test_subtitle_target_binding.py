"""Regression tests for the primary target subtitle line and extra requests."""
import ast
from pathlib import Path
from livetranslate.paths import PACKAGE_DIR, RESOURCE_DIR
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from livetranslate.subtitles.lines import (
    PRIMARY_TRANSLATION, EXTRA_TRANSLATION, LINE_LANGUAGE_VERSION,
    normalize_subtitle_lines, extra_target_languages, subtitle_translation,
)

ROOT = PACKAGE_DIR


def _subtitle_defaults():
    tree = ast.parse((ROOT / "subtitles/defaults.py").read_text(encoding="utf-8"))
    nodes = [
        node for node in tree.body
        if (isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "DEFAULT_SUBTITLE_WIN_SETTINGS"
            for target in node.targets
        )) or (isinstance(node, ast.FunctionDef) and node.name == "_merge_settings")
    ]
    ns = {
        "PRIMARY_TRANSLATION": PRIMARY_TRANSLATION, "LINE_LANGUAGE_VERSION": LINE_LANGUAGE_VERSION,
        "normalize_subtitle_lines": normalize_subtitle_lines,
    }
    exec(compile(ast.Module(body=nodes, type_ignores=[]), "ui/subtitle_window.py", "exec"), ns)
    return ns["DEFAULT_SUBTITLE_WIN_SETTINGS"], ns["_merge_settings"]


def _translate_segment():
    tree = ast.parse((ROOT / "pipeline/controller.py").read_text(encoding="utf-8"))
    node = next(node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)
                and node.name == "_translate_segment")
    ns = {"log": Mock()}
    exec(compile(ast.Module(body=[node], type_ignores=[]), "pipeline/controller.py", "exec"), ns)
    return ns["_translate_segment"]


class SubtitleTargetBindingTests(unittest.TestCase):
    def setUp(self):
        self.defaults, self.merge = _subtitle_defaults()

    def test_default_original_and_primary_have_no_extra_requests(self):
        lines = self.merge(self.defaults, {})["lines"]
        self.assertEqual([line["type"] for line in lines], ["original", PRIMARY_TRANSLATION])
        self.assertNotIn("lang", lines[1])
        self.assertEqual(extra_target_languages(lines), set())

    def test_legacy_migration_keeps_styles_and_additional_languages(self):
        old = {
            "lines": [
                {"type": "original", "font_size": 20},
                {"type": "translation", "lang": "zh-hans", "font_size": 32},
                {"type": "translation", "lang": "en", "color": "#FF0000"},
                {"type": "translation", "lang": "ko", "enabled": False},
            ],
        }
        new = self.merge(self.defaults, old)
        self.assertEqual(new["line_language_version"], LINE_LANGUAGE_VERSION)
        self.assertEqual(new["lines"][1], {"type": PRIMARY_TRANSLATION, "font_size": 32})
        self.assertEqual(new["lines"][2:], old["lines"][2:])
        self.assertEqual(extra_target_languages(new["lines"]), {"en"})
        self.assertEqual(old["lines"][1]["lang"], "zh-hans")
        self.assertEqual(self.merge(self.defaults, new), new)

    def test_intentionally_removed_primary_does_not_migrate_extra(self):
        settings = {
            "line_language_version": LINE_LANGUAGE_VERSION,
            "lines": [{"type": EXTRA_TRANSLATION, "lang": "en"}],
        }
        self.assertEqual(self.merge(self.defaults, settings)["lines"], settings["lines"])

    def test_primary_rendering_follows_request_and_extra_is_exact(self):
        primary = {"type": PRIMARY_TRANSLATION}
        extra = {"type": EXTRA_TRANSLATION, "lang": "en"}
        for lang, text in [("zh-hans", "簡"), ("zh-hant", "繁"), ("ja", "翻訳")]:
            values = {"": text, lang: text, "en": "English"}
            self.assertEqual(subtitle_translation(primary, values), text)
            self.assertEqual(subtitle_translation(extra, values), "English")
            self.assertEqual(subtitle_translation(extra, {"": text, lang: text}), "")
        self.assertEqual(subtitle_translation(primary, "legacy"), "legacy")
        self.assertEqual(subtitle_translation(primary, {"ja": "legacy"}), "legacy")

    def test_switching_target_does_not_request_old_primary(self):
        lines = self.merge(self.defaults, {})["lines"]
        subwin = Mock()
        subwin.isVisible.return_value = True
        subwin.get_target_languages.side_effect = lambda: extra_target_languages(lines)
        translator = Mock(uses_plamo_gateway=False)
        app = SimpleNamespace(
            _translator=translator, _target_language="zh-hans", _subwin=subwin,
            _translate_primary=Mock(), _translate_extra_langs=Mock(), _transcript=Mock(),
            _overlay=None,
        )
        segment = _translate_segment()
        for lang in ("zh-hans", "zh-hant", "en"):
            app._target_language = lang
            segment(app, 1, "source", "ja")
            app._translate_primary.assert_called_with(1, "source", "ja", translator, lang, set())
        lines.append({"type": EXTRA_TRANSLATION, "lang": "en"})
        app._target_language = "zh-hant"
        segment(app, 2, "source", "ja")
        app._translate_primary.assert_called_with(2, "source", "ja", translator, "zh-hant", {"en"})
        app._target_language = "en"
        segment(app, 3, "source", "ja")
        app._translate_primary.assert_called_with(3, "source", "ja", translator, "en", set())

    def test_same_language_primary_still_uses_primary_slot(self):
        subwin = Mock()
        subwin.isVisible.return_value = True
        subwin.get_target_languages.return_value = set()
        app = SimpleNamespace(
            _translator=Mock(uses_plamo_gateway=False), _target_language="ja",
            _subwin=subwin, _translate_extra_langs=Mock(), _transcript=Mock(), _overlay=None,
        )
        _translate_segment()(app, 1, "原文", "ja")
        subwin.update_text.assert_called_once_with("原文", {"ja": "原文", "": "原文"})


if __name__ == "__main__":
    unittest.main()
