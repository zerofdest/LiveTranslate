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
            "QMessageBox": SimpleNamespace(warning=self.warning),
            "t": lambda key: "{error}" if key == "local_open_failed" else key,
        }
        exec(compile(ast.Module(body=[handler], type_ignores=[]), "<glossary folder>", "exec"), namespace)
        self.open_folder = namespace["_open_glossary_folder"]
        self.edit = Mock()
        self.panel = SimpleNamespace(_glossary_edit=self.edit)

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


if __name__ == "__main__":
    unittest.main()
