"""Glossary file handling: real widget, mocked OS launch/dialog boundaries."""
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from livetranslate.ui.settings import translation_local as ui
from livetranslate.translation.plamo.glossary import convert_glossary, convert_hymt_glossary


@pytest.fixture
def glossary_widget(qt, tmp_path, monkeypatch):
    launch, warning, browse = Mock(return_value=True), Mock(), Mock()
    monkeypatch.setattr(ui, "QDesktopServices", SimpleNamespace(openUrl=launch))
    monkeypatch.setattr(ui.SilentMessageBox, "warning", warning)
    monkeypatch.setattr(ui, "QFileDialog", SimpleNamespace(getOpenFileName=browse))
    widget = ui.LocalTranslationSettings({})
    yield widget, launch, warning, browse
    widget.close()
    widget.deleteLater()


@pytest.mark.parametrize("name", ["terms.md", "terms", "詞彙表 #1.csv", "terms.custom"])
def test_open_glossary_text_files(glossary_widget, tmp_path, name):
    widget, launch, warning, _ = glossary_widget
    source = tmp_path / name
    source.write_text("source,target", encoding="utf-8")
    widget._glossary_edit.setText(str(source))
    widget._open_glossary()
    assert Path(launch.call_args.args[0].toLocalFile()) == source
    warning.assert_not_called()


@pytest.mark.parametrize("name", ["terms.bat", "terms.EXE", "terms.ps1", "terms.lnk", "terms.py", "missing.md", "."])
def test_unsafe_or_missing_glossary_is_not_launched(glossary_widget, tmp_path, name):
    widget, launch, warning, _ = glossary_widget
    path = tmp_path / name
    if name not in (".", "missing.md"):
        path.write_text("source,target")
    widget._glossary_edit.setText(str(path))
    widget._open_glossary()
    launch.assert_not_called()
    warning.assert_called_once()


@pytest.mark.parametrize("exists", [True, False])
def test_open_parent_folder(glossary_widget, tmp_path, exists):
    widget, launch, warning, _ = glossary_widget
    parent = tmp_path / "terms"
    if exists:
        parent.mkdir()
    widget._glossary_edit.setText(str(parent / "glossary.md"))
    widget._open_glossary_folder()
    if exists:
        assert Path(launch.call_args.args[0].toLocalFile()) == parent
        warning.assert_not_called()
    else:
        launch.assert_not_called()
        warning.assert_called_once()
        assert not parent.exists()


def test_blank_and_failed_launch(glossary_widget, tmp_path):
    widget, launch, warning, _ = glossary_widget
    widget._glossary_edit.setText(" ")
    widget._open_glossary()
    widget._open_glossary_folder()
    launch.assert_not_called()
    warning.assert_not_called()
    file = tmp_path / "terms"
    file.write_text("a,b")
    widget._glossary_edit.setText(str(file))
    launch.return_value = False
    widget._open_glossary()
    warning.assert_called_once()


def test_browse_accepts_any_suffix(glossary_widget, tmp_path):
    widget, _, _, browse = glossary_widget
    file = tmp_path / "terms.md"
    browse.return_value = (str(file), "All files (*)")
    widget._choose_glossary()
    assert browse.call_args.args[-1] == "All files (*)"
    assert widget._glossary_edit.text() == str(file)


@pytest.mark.parametrize("suffix", ["", ".txt", ".md", ".csv"])
def test_compilers_accept_arbitrary_suffix(tmp_path, suffix):
    path = tmp_path / ("terms" + suffix)
    path.write_text("# Names\n猫,貓\n", encoding="utf-8")
    expected = [{"source": "猫", "target": "貓"}]
    assert convert_glossary(path, tmp_path / "out.json") == expected
    assert convert_hymt_glossary(path, tmp_path / "out.txt") == expected
