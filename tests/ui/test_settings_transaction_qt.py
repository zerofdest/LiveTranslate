"""Real settings transactions, draft/committed state, and restart policies."""
import json
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

from PyQt6.QtTest import QTest
from livetranslate.config.defaults import STARTUP_CONFIG, DEFAULT_TARGET_LANGUAGE

# Transaction/restart policies exercised on real panels; only runtime probe,
# download and device interfaces are mocked.
import pytest
from livetranslate.asr.local_settings import CRISPASR_SETTINGS
from livetranslate.translation.local.config import LOCAL_BACKEND
from livetranslate.translation.local.catalog import PLAMO_8B_MODEL, HYMT_18B_MODELS


@pytest.fixture
def transaction(qt, tmp_path, monkeypatch):
    from livetranslate.ui.settings import panel as module
    from livetranslate.audio import capture
    from livetranslate.config import settings as store
    from livetranslate.ui.settings.crispasr_local import CrispASRLocalSettings
    from livetranslate.ui.settings.translation_local import LocalTranslationSettings

    path = tmp_path / "settings.json"
    path.write_text("{}")
    monkeypatch.setattr(module, "SETTINGS_FILE", path)
    monkeypatch.setattr(store, "SETTINGS_FILE", path)
    monkeypatch.setattr(module, "GLOSSARY_JSON_PATH", tmp_path / "glossary.json")
    monkeypatch.setattr(module, "HYMT_GLOSSARY_PATH", tmp_path / "hymt.txt")
    monkeypatch.setattr(capture, "list_input_devices", lambda: [])
    monkeypatch.setattr(capture, "list_output_devices", lambda: [])
    monkeypatch.setattr(CrispASRLocalSettings, "check_for_confirmation",
                        lambda self: self.confirmation_checked.emit(True))
    monkeypatch.setattr(LocalTranslationSettings, "check_for_confirmation",
                        lambda self: self.confirmation_checked.emit(True))
    monkeypatch.setattr(module.SilentMessageBox, "warning", Mock())
    monkeypatch.setattr(module.SilentMessageBox, "information", Mock())
    panels = []

    def make(**saved):
        p = module.ControlPanel(deepcopy(STARTUP_CONFIG), saved_settings=saved)
        panels.append(p)
        p.show()
        qt.processEvents()
        restart, applied = Mock(), Mock()
        p.restart_requested.connect(restart)
        p.settings_changed.connect(applied)
        return p, restart, applied, path

    yield make
    for p in panels:
        p.close()
        p.deleteLater()
    qt.processEvents()


@pytest.mark.parametrize("setting,value,need_restart", [
    ("asr_language", "en", False),
    ("vad_threshold", 0.75, False),
    ("neg_threshold", 0.25, False),
    ("vad_min_silence_duration_ms", 750, False),
    ("max_speech", 6.5, False),
    ("asr_model", "haas-ja-v1.0", True),
    ("ui_lang", "ja", True),
])
def test_commit_asr_or_language_change(transaction, setting, value, need_restart):
    p, restart, applied, path = transaction(ui_lang="en")
    if setting == "asr_language":
        p._asr_lang.setCurrentIndex(p._asr_lang.findData(value))
    elif setting == "ui_lang":
        p._ui_lang_combo.setCurrentIndex(p._ui_lang_combo.findData(value))
    elif setting == "asr_model":
        p._crispasr_local._asr_combo.setCurrentText(value)
    else:
        getattr(p._crispasr_local, "_" + setting).setValue(value)
    p._confirm_settings()
    saved = json.loads(path.read_text())
    assert (saved if setting in ("asr_language", "ui_lang") else saved[CRISPASR_SETTINGS])[setting] == value
    assert restart.call_count == int(need_restart)
    assert applied.call_count == int(not need_restart)


def test_external_updates_and_copy_are_preserved(transaction):
    p, restart, applied, path = transaction()
    # An externally changed window position must survive a simultaneous draft edit.
    p._current_settings["subtitle_mode"]["window_x"] = 300
    p._subtitle_widget._width_spin.setValue(1400)
    p._timeout_spin.setValue(31)
    snapshot = p.get_settings()
    snapshot["models"][0]["name"] = "mutated"
    assert p.get_settings()["models"][0]["name"] != "mutated"
    p._confirm_settings()
    saved = json.loads(path.read_text())
    assert saved["subtitle_mode"]["window_x"] == 300
    assert saved["subtitle_mode"]["window_width"] == 1400
    assert saved["timeout"] == 31
    restart.assert_not_called()


def test_cancel_pending_validation_cannot_commit(transaction, monkeypatch):
    p, restart, applied, path = transaction(translation_backend=LOCAL_BACKEND)
    probe = Mock()
    monkeypatch.setattr(p._local_translation, "check_for_confirmation", probe)
    p._local_translation._model_combo.setCurrentText(PLAMO_8B_MODEL)
    p._confirm_settings()
    probe.assert_called_once()
    p.close()
    p._local_confirmation_checked(True)
    assert path.read_text() == "{}"
    restart.assert_not_called()
    applied.assert_not_called()


def test_local_model_and_ui_language_restart_only_once(transaction):
    p, restart, applied, path = transaction(translation_backend=LOCAL_BACKEND)
    p._local_translation._model_combo.setCurrentText(PLAMO_8B_MODEL)
    p._ui_lang_combo.setCurrentIndex(p._ui_lang_combo.findData("ja"))
    p._confirm_settings()
    saved = json.loads(path.read_text())
    assert saved[LOCAL_BACKEND]["model"] == PLAMO_8B_MODEL
    assert saved["ui_lang"] == "ja"
    restart.assert_called_once()
    applied.assert_not_called()


def test_glossary_refresh_and_rollback(transaction, tmp_path, monkeypatch):
    from livetranslate.ui.settings import panel as module
    p, restart, applied, path = transaction(translation_backend=LOCAL_BACKEND)
    source = tmp_path / "terms.txt"
    source.write_text("a,b\n")
    p._local_translation._glossary_edit.setText(str(source))
    p._update_glossary(str(source))
    output = tmp_path / "glossary.json"
    assert not output.exists()
    p._confirm_settings()
    first = json.loads(path.read_text())
    assert json.loads(output.read_text()) == [{"source":"a","target":"b"}]
    p.show()
    source.write_text("a,c\n")
    p._update_glossary(str(source))
    assert json.loads(output.read_text())[0]["target"] == "b"
    with monkeypatch.context() as m:
        m.setattr(module, "_save_settings", Mock(return_value=False))
        p._confirm_settings()
        assert json.loads(output.read_text())[0]["target"] == "b"
        assert json.loads(path.read_text()) == first
    p._confirm_settings()
    second = json.loads(path.read_text())
    assert json.loads(output.read_text())[0]["target"] == "c"
    assert first[LOCAL_BACKEND]["glossary_revision"] != second[LOCAL_BACKEND]["glossary_revision"]
    restart.assert_not_called()


def test_invalid_glossary_disables_only_on_confirm(transaction, tmp_path):
    p, restart, applied, path = transaction(translation_backend=LOCAL_BACKEND)
    source = tmp_path / "invalid.txt"
    source.write_text("bad")
    p._local_translation._glossary_edit.setText(str(source))
    p._update_glossary(str(source))
    assert path.read_text() == "{}"
    p._confirm_settings()
    assert not json.loads(path.read_text())[LOCAL_BACKEND]["glossary_enabled"]
    restart.assert_not_called()


def test_failed_model_change_does_not_restart(transaction, monkeypatch):
    from livetranslate.ui.settings import panel as module
    p, restart, applied, path = transaction()
    before = p.get_settings()
    p._crispasr_local._asr_combo.setCurrentText("haas-ja-v1.0")
    monkeypatch.setattr(module, "_save_settings", Mock(return_value=False))
    p._confirm_settings()
    assert p.get_settings() == before
    assert path.read_text() == "{}"
    restart.assert_not_called()
    applied.assert_not_called()


def test_switch_glossary_format_rolls_back_on_failed_commit(transaction, tmp_path, monkeypatch):
    from livetranslate.ui.settings import panel as module
    p, restart, applied, path = transaction(translation_backend=LOCAL_BACKEND)
    source = tmp_path / "terms.txt"
    source.write_text("a,b\n")
    p._local_translation._glossary_edit.setText(str(source))
    p._confirm_settings()
    before = json.loads(path.read_text())
    p.show()
    output = tmp_path / "hymt.txt"
    output.write_text("old glossary\n")
    p._local_translation._model_combo.setCurrentText(HYMT_18B_MODELS[0])
    with monkeypatch.context() as m:
        m.setattr(module, "_save_settings", Mock(return_value=False))
        p._confirm_settings()
        assert output.read_text() == "old glossary\n"
        assert json.loads(path.read_text()) == before
        restart.assert_not_called()
    p._confirm_settings()
    assert output.read_text() == "a translates to b\n"
    assert json.loads(path.read_text())[LOCAL_BACKEND]["model"] == HYMT_18B_MODELS[0]
    restart.assert_called_once()



def test_glossary_shortcut_opens_source_without_switching_backend(transaction, tmp_path, monkeypatch, qt):
    from livetranslate.ui.settings import translation_local

    p, restart, applied, path = transaction()
    source = tmp_path / "terms.md"
    source.write_text("source,target")
    p._local_translation._glossary_edit.setText(str(source))
    before = p.get_settings()
    launch = Mock(return_value=True)
    monkeypatch.setattr(translation_local, "QDesktopServices", SimpleNamespace(openUrl=launch))
    p._tabs.setCurrentIndex(0)
    p.open_glossary()
    qt.processEvents()
    launch.assert_called_once()
    assert Path(launch.call_args.args[0].toLocalFile()) == source
    assert p._tabs.currentWidget() is p._translation_tab
    assert p._local_translation._glossary_open.isVisible()
    assert p.get_settings() == before
    assert path.read_text() == "{}"
    applied.assert_not_called()


def test_flusher_url_tracks_draft_language_and_port(transaction):
    p, restart, applied, path = transaction()
    local = p._local_translation
    assert local._flusher_url.text() == f"http://127.0.0.1:9999/translate?q=$q&sl=auto&tl={DEFAULT_TARGET_LANGUAGE}"
    p._asr_lang.setCurrentIndex(p._asr_lang.findData("ja"))
    p.update_subtitle_target_language("zh-hant")
    local._port.setValue(8123)
    assert local._flusher_url.text() == "http://127.0.0.1:8123/translate?q=$q&sl=ja&tl=zh-hant"
    p.sync_external_asr_language("en")
    assert local._flusher_url.text() == "http://127.0.0.1:8123/translate?q=$q&sl=en&tl=zh-hant"
    assert p.get_settings()[LOCAL_BACKEND]["port"] == 9999
    assert path.read_text() == "{}"


def test_close_reopen_discards_all_unsaved_tabs(transaction, qt):
    p, restart, applied, path = transaction()
    before = p.get_settings()
    p._timeout_spin.setValue(p._timeout_spin.value() + 1)
    p._prompt_edit.setPlainText("Unsaved prompt")
    p._subtitle_widget._width_spin.setValue(p._subtitle_widget._width_spin.value() + 50)
    p._orig_font_size.setValue(p._orig_font_size.value() + 1)
    p._auto_save_transcript_cb.setChecked(not p._auto_save_transcript_cb.isChecked())
    p._local_translation._ctx_size.setValue(p._local_translation._ctx_size.value() + 128)
    p._model_list.setCurrentRow(0)
    p._dup_model()
    QTest.qWait(700)  # Allow any scheduled draft-only UI updates to run.
    assert p.get_settings() == before
    assert path.read_text() == "{}"
    applied.assert_not_called()
    p.close()
    p.show()
    qt.processEvents()
    p._collect_draft_settings()
    assert p._draft_settings == before
    assert p._model_list.count() == len(before["models"])


def test_confirm_then_hide_preserves_last_commit(transaction, qt):
    p, restart, applied, path = transaction()
    value = p._timeout_spin.value() + 1
    p._timeout_spin.setValue(value)
    p._prompt_edit.setPlainText("Confirmed prompt")
    p._subtitle_widget._width_spin.setValue(1400)
    p._confirm_settings()
    saved = json.loads(path.read_text())
    assert saved["timeout"] == value
    assert saved["subtitle_mode"]["window_width"] == 1400
    assert saved["translation_prompts"]["openai_compatible"] == "Confirmed prompt"
    p.show()
    qt.processEvents()
    p._timeout_spin.setValue(value + 1)
    p.hide()
    p.show()
    qt.processEvents()
    assert p._timeout_spin.value() == value
    assert json.loads(path.read_text()) == saved
    applied.assert_called_once()
