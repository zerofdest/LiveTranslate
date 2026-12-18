"""Headless tests for opening the source glossary's directory."""
import ast
from pathlib import Path
from livetranslate.paths import PACKAGE_DIR, RESOURCE_DIR
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import Mock



class GlossaryFolderTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.desktop = Mock(return_value=True)
        self.warning = Mock()
        tree = ast.parse((PACKAGE_DIR / "ui/settings/translation_local.py").read_text(encoding="utf-8"))
        cls = next(node for node in tree.body if isinstance(node, ast.ClassDef)
                   and node.name == "LocalTranslationSettings")
        handler = next(node for node in cls.body if isinstance(node, ast.FunctionDef)
                       and node.name == "_open_glossary_folder")
        namespace = {
            "glossary_path": lambda value: self.root / Path(value).expanduser(),
            "QDesktopServices": SimpleNamespace(openUrl=self.desktop),
            "QUrl": SimpleNamespace(fromLocalFile=lambda value: value),
            "SilentMessageBox": SimpleNamespace(warning=self.warning),
            "t": lambda key: "{error}" if key == "local_open_failed" else key,
        }
        exec(compile(ast.Module(body=[handler], type_ignores=[]), "<glossary folder>", "exec"), namespace)
        self.open_folder = namespace["_open_glossary_folder"]
        self.edit = Mock()
        self.panel = SimpleNamespace(_glossary_edit=self.edit, _glossary_section=Mock())

    def test_opens_parent_of_source_file_not_file_itself(self):
        directory = self.root / "glossaries"
        directory.mkdir()
        self.edit.text.return_value = "glossaries/terms.txt"
        self.open_folder(self.panel)
        self.desktop.assert_called_once_with(str(directory))
        self.warning.assert_not_called()

    def test_missing_folder_reports_error_without_creating_directory(self):
        self.edit.text.return_value = "missing/terms.txt"
        self.open_folder(self.panel)
        self.desktop.assert_not_called()
        self.warning.assert_called_once()
        self.assertFalse((self.root / "missing").exists())

    def test_empty_path_does_nothing(self):
        self.edit.text.return_value = "  "
        self.open_folder(self.panel)
        self.desktop.assert_not_called()
        self.warning.assert_not_called()


def load_handler(path, class_name, method, namespace):
    tree = ast.parse((PACKAGE_DIR / path).read_text(encoding="utf-8"))
    cls = next(node for node in tree.body if isinstance(node, ast.ClassDef)
               and node.name == class_name)
    handler = next(node for node in cls.body if isinstance(node, ast.FunctionDef)
                   and node.name == method)
    exec(compile(ast.Module(body=[handler], type_ignores=[]), path, "exec"), namespace)
    return namespace[method]


class GlossaryOpenTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.launch = Mock(return_value=True)
        self.warning = Mock()
        self.browse = Mock(return_value=("", ""))
        namespace = {
            "glossary_path": lambda value: self.root / value,
            "QDesktopServices": SimpleNamespace(openUrl=self.launch),
            "QUrl": SimpleNamespace(fromLocalFile=lambda value: value),
            "SilentMessageBox": SimpleNamespace(warning=self.warning),
            "QFileDialog": SimpleNamespace(getOpenFileName=self.browse),
            "t": lambda key: "{error}" if key == "glossary_open_failed" else key,
        }
        self.open_file = load_handler("ui/settings/translation_local.py",
                                      "LocalTranslationSettings", "_open_glossary", namespace)
        self.choose_file = load_handler("ui/settings/translation_local.py",
                                        "LocalTranslationSettings", "_choose_glossary", namespace)
        self.panel = SimpleNamespace(_glossary_edit=Mock(), _glossary_section=Mock())

    def test_opens_text_files_with_default_application(self):
        for name in ("terms.txt", "terms.md", "terms", "terms data.csv", "詞彙表 #1.md", "terms.custom"):
            with self.subTest(name=name):
                path = self.root / name
                path.write_text("source,target", encoding="utf-8")
                self.panel._glossary_edit.text.return_value = name
                self.open_file(self.panel)
                self.assertEqual(self.launch.call_args.args, (str(path),))
        self.warning.assert_not_called()

    def test_dangerous_shell_associations_are_not_launched(self):
        for name in ("terms.bat", "terms.EXE", "terms.ps1", "terms.lnk", "terms.py"):
            path = self.root / name
            path.write_text("source,target", encoding="utf-8")
            self.panel._glossary_edit.text.return_value = name
            self.open_file(self.panel)
        self.launch.assert_not_called()
        self.assertEqual(self.warning.call_count, 5)

    def test_missing_or_directory_is_not_opened(self):
        for name in ("missing.md", "."):
            self.panel._glossary_edit.text.return_value = name
            self.open_file(self.panel)
        self.launch.assert_not_called()
        self.assertEqual(self.warning.call_count, 2)

    def test_failed_launch_reports_error(self):
        (self.root / "terms.md").write_text("source,target", encoding="utf-8")
        self.panel._glossary_edit.text.return_value = "terms.md"
        self.launch.return_value = False
        self.open_file(self.panel)
        self.warning.assert_called_once()

    def test_empty_path_does_nothing(self):
        self.panel._glossary_edit.text.return_value = " "
        self.open_file(self.panel)
        self.launch.assert_not_called()
        self.warning.assert_not_called()

    def test_browse_accepts_all_extensions(self):
        self.browse.return_value = (str(self.root / "terms.md"), "All files (*)")
        self.choose_file(self.panel)
        self.assertEqual(self.browse.call_args.args[-1], "All files (*)")
        self.panel._glossary_edit.setText.assert_called_once_with(str(self.root / "terms.md"))

    def test_both_compilers_accept_arbitrary_suffixes(self):
        from livetranslate.translation.plamo.glossary import convert_glossary, convert_hymt_glossary
        expected = [{"source": "猫", "target": "貓"}]
        for name in ("terms.txt", "terms.md", "terms", "terms.csv"):
            path = self.root / name
            path.write_text("# Names\n猫,貓\n", encoding="utf-8")
            self.assertEqual(convert_glossary(str(path), self.root / "out.json"), expected)
            self.assertEqual(convert_hymt_glossary(str(path), self.root / "out.txt"), expected)


class GlossaryNavigationTests(unittest.TestCase):
    def setUp(self):
        self.timer = Mock()
        namespace = {"QTimer": SimpleNamespace(singleShot=self.timer)}
        self.open_glossary = load_handler("ui/settings/panel.py", "ControlPanel",
                                          "open_glossary", namespace)
        self.open_from_tab = load_handler("ui/settings/panel.py", "ControlPanel",
                                          "_open_glossary_from_tab", namespace)
        self.panel = Mock()
        self.panel.isVisible.return_value = True
        self.panel.isMinimized.return_value = False
        self.panel._tabs.isEnabled.return_value = True
        self.panel._local_translation._glossary_open.isEnabled.return_value = True

    def test_show_switch_and_click_use_same_button(self):
        self.open_glossary(self.panel)
        self.panel.show.assert_called_once()
        self.panel._tabs.setCurrentWidget.assert_called_once_with(self.panel._translation_tab)
        self.timer.assert_called_once_with(0, self.panel._open_glossary_from_tab)
        self.open_from_tab(self.panel)
        self.panel._translation_tab.ensureWidgetVisible.assert_called_once_with(
            self.panel._local_translation._glossary_section)
        self.panel._local_translation._glossary_open.click.assert_called_once()
        self.panel._translation_backend.setCurrentIndex.assert_not_called()

    def test_minimized_window_restored(self):
        self.panel.isMinimized.return_value = True
        self.open_glossary(self.panel)
        self.panel.showNormal.assert_called_once()
        self.panel.show.assert_not_called()

    def test_no_path_focuses_input(self):
        local = self.panel._local_translation
        local._glossary_open.isEnabled.return_value = False
        self.open_from_tab(self.panel)
        local._glossary_edit.setFocus.assert_called_once()
        local._glossary_open.click.assert_not_called()


if __name__ == "__main__":
    unittest.main()
