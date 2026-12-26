"""Commit/cancel/restart behavior through real settings panels and service."""
from copy import deepcopy
from contextlib import nullcontext
import json
import logging
from unittest.mock import Mock

import pytest
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication

from livetranslate.config import settings as store
from livetranslate import app as bootstrap_app, gui
from livetranslate.i18n import t, get_lang, set_lang
from livetranslate.pipeline import controller
from livetranslate.audio import capture
from livetranslate.config.defaults import (
    ASR_DEFAULT, ASR_LANGUAGE_MODELS_KEY, ASR_PARAMETER_DEFAULTS, DEFAULT_TARGET_LANGUAGE,
    HAAS_ASR_MODEL, STARTUP_CONFIG,
)
from livetranslate.config.service import SettingsService
from livetranslate.asr.local_settings import CRISPASR_SETTINGS
from livetranslate.translation.local.config import LOCAL_BACKEND
from livetranslate.translation.local.catalog import PLAMO_8B_MODEL, HYMT_18B_MODELS
from livetranslate.translation.glossary import GlossaryIndex

@pytest.fixture
def service(tmp_path, monkeypatch):
    model = {"name": "API", "model": "api", "api_base": "http://localhost/v1", "api_key": "none"}
    saved = {"translation_backend": "openai_compatible", "models": [model, {**model, "name": "PLaMo", "model": "plamo-3-translate-8b"}],
             "active_model": 0, "target_language": "fa", "asr_language": "auto",
             "subtitle_mode": {"window_x": 10, "window_y": 20, "enabled": False, "click_through": False}}
    path = tmp_path / "settings.json"
    path.write_text(json.dumps(saved))
    svc = SettingsService(deepcopy(STARTUP_CONFIG), saved, path=path,
                          glossary_path=tmp_path / "glossary_index.json")
    svc.initialize_effective(svc.snapshot())
    writes = Mock(wraps=store.atomic_text)
    monkeypatch.setattr(store, "atomic_text", writes)
    return svc, path, writes


def test_model_and_language_fallback_commit_in_one_write(service):
    svc, path, writes = service
    events = []
    svc.committed.connect(lambda old, new, origin: events.append(("commit", new)))
    svc.settings_changed.connect(lambda new: events.append(("runtime", new)))
    svc.model_changed.connect(lambda model: events.append(("model", model)))
    assert svc.commit_changes({"active_model": 1})
    writes.assert_called_once()
    saved = json.loads(path.read_text())
    assert saved["active_model"] == 1
    assert saved["target_language"] == DEFAULT_TARGET_LANGUAGE
    assert svc.snapshot() == saved
    assert [event[0] for event in events] == ["commit", "model", "runtime"]
    assert events[0][1] == saved
    assert events[2][1]["target_language"] == saved["target_language"]
    assert "models" not in events[2][1]  # runtime receives only relevant fields
    assert svc.commit_changes({"active_model": 1})
    writes.assert_called_once()
    assert len(events) == 3


def test_haas_source_language_is_normalized_in_committed_settings(service):
    from livetranslate.config.normalize import startup_values

    svc, path, writes = service
    saved = svc.snapshot()
    saved[CRISPASR_SETTINGS] = {"asr_model": "haas-ja-v1.0", "model_path": "custom-models"}
    saved["asr_language"] = "en"
    effective = startup_values(saved)[CRISPASR_SETTINGS]
    assert effective["asr_model"] == "haas-ja-v1.5"
    assert effective["model_path"] == "custom-models"
    restored = SettingsService(deepcopy(STARTUP_CONFIG), saved, path=path)
    assert restored.snapshot()["asr_language"] == "ja"

    assert svc.commit_changes({CRISPASR_SETTINGS: {"asr_model": "haas-ja-v1.5"}}).restart_required
    assert svc.snapshot()["asr_language"] == json.loads(path.read_text())["asr_language"] == "ja"
    writes.assert_called_once()
    assert svc.commit_changes({"asr_language": "zh"})
    assert svc.snapshot()["asr_language"] == "ja"
    writes.assert_called_once()
    assert svc.commit_changes({CRISPASR_SETTINGS: {"asr_model": "cohere-transcribe-2"},
                               "asr_language": "en"})
    assert svc.snapshot()["asr_language"] == "en"


def test_failed_save_does_not_publish_or_mutate(service):
    svc, path, writes = service
    before, disk = svc.snapshot(), path.read_bytes()
    changed, runtime, model, restart = Mock(), Mock(), Mock(), Mock()
    svc.committed.connect(changed)
    svc.settings_changed.connect(runtime)
    svc.model_changed.connect(model)
    svc.restart_requested.connect(restart)
    writes.side_effect = PermissionError("read-only")
    assert not svc.commit_changes({"target_language": "ja", "active_model": 1, "ui_lang": "ja"})
    assert svc.snapshot() == before
    assert path.read_bytes() == disk
    writes.assert_called_once()
    for signal in (changed, runtime, model, restart):
        signal.assert_not_called()


def test_nested_patch_and_draft_merge_without_runtime_churn(service):
    svc, path, writes = service
    runtime, model = Mock(), Mock()
    svc.settings_changed.connect(runtime)
    svc.model_changed.connect(model)
    baseline = svc.snapshot()
    draft = deepcopy(baseline)
    draft["subtitle_mode"]["click_through"] = True
    assert svc.commit_changes({"subtitle_mode": {"window_x": 500}})
    assert svc.commit_changes({"subtitle_mode": {"enabled": True}})
    assert svc.commit_changes(draft, baseline=baseline, origin="panel",
                              extra_changes={"overlay_x": 123})
    saved = json.loads(path.read_text())
    assert saved["subtitle_mode"] == {"window_x": 500, "window_y": 20,
                                      "enabled": True, "click_through": True}
    assert saved["overlay_x"] == 123
    assert writes.call_count == 3
    runtime.assert_not_called()
    model.assert_not_called()


def test_invalid_settings_never_reach_persistence(service):
    svc, path, writes = service
    before = svc.snapshot()
    assert not svc.commit_changes({"active_model": 99})
    assert not svc.commit_changes({CRISPASR_SETTINGS: {"vad_threshold": .2, "neg_threshold": .7}})
    assert not svc.commit_changes({CRISPASR_SETTINGS: {"vad_min_speech_duration_ms": -1}})
    assert not svc.commit_changes({"subtitle_mode": {"enabled": "true"}})
    assert svc.snapshot() == before
    writes.assert_not_called()


@pytest.fixture
def transaction(qt, tmp_path, monkeypatch):
    from livetranslate.ui.settings import panel as module
    from livetranslate.audio import capture
    from livetranslate.config import settings as store
    from livetranslate.ui.settings.crispasr_local import CrispASRLocalSettings
    from livetranslate.ui.settings.translation_local import LocalTranslationSettings

    path = tmp_path / "settings.json"
    path.write_text("{}")
    monkeypatch.setattr(store, "SETTINGS_FILE", path)
    from livetranslate.config import service
    monkeypatch.setattr(service, "GLOSSARY_INDEX_FILE", tmp_path / "glossary_index.json")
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
        p.settings_service.restart_requested.connect(restart)
        p.settings_service.settings_changed.connect(applied)
        return p, restart, applied, path

    yield make
    for p in panels:
        p.close()
        p.deleteLater()
    qt.processEvents()


def test_settings_initial_width_and_narrow_window_access(transaction, monkeypatch, qt):
    from PyQt6.QtCore import Qt
    from livetranslate.ui.settings import panel as module

    # Simulate a wide localized label without depending on the platform font.
    monkeypatch.setattr(module, "t", lambda key: "Audio device " * 20
                        if key == "label_audio" else t(key))
    panel, *_ = transaction()
    available_width = panel.screen().availableGeometry().width() - 32
    assert panel.width() >= min(600, max(panel.minimumWidth(), available_width))

    # A deliberate narrow resize must still allow access to the right edge.
    panel.resize(panel.minimumWidth(), panel.height())
    qt.processEvents()
    area = panel._tabs.widget(0)
    assert area.horizontalScrollBarPolicy() == Qt.ScrollBarPolicy.ScrollBarAsNeeded
    assert area.horizontalScrollBar().maximum() > 0
    area.horizontalScrollBar().setValue(area.horizontalScrollBar().maximum())
    assert area.horizontalScrollBar().value() > 0

    # Opening Settings again preserves the user's chosen width.
    width = panel.width()
    panel.close()
    panel.show()
    qt.processEvents()
    assert panel.width() == width


def test_settings_window_geometry_saved_and_restored(transaction, qt):
    panel, restart, applied, path = transaction()
    screen = panel.screen()
    assert panel.frameGeometry().top() == screen.geometry().top()
    assert json.loads(path.read_text()) == {}  # first fit must not write
    # Move and resize, then let the debounce timer write independently of Confirm.
    target = screen.geometry().topLeft()
    panel.move(target.x() + 35, target.y() + 40)
    panel.resize(panel.width(), panel.minimumHeight() + 25)
    QTest.qWait(600)
    saved = json.loads(path.read_text())
    keys = ("panel_x", "panel_y", "panel_h")
    assert tuple(saved[k] for k in keys) == panel._window_geometry()
    restart.assert_not_called()
    applied.assert_not_called()
    # Closing immediately flushes any outstanding drag/resize.
    panel.move(target.x() + 45, target.y() + 50)
    panel.resize(panel.width(), panel.minimumHeight() + 35)
    expected = panel._window_geometry()
    panel.close()
    saved = json.loads(path.read_text())
    assert tuple(saved[k] for k in keys) == expected
    panel.show()
    qt.processEvents()
    assert panel._window_geometry() == expected
    # Simulate a fresh process with the persisted settings.
    restored, *_ = transaction(**saved)
    assert restored._window_geometry() == expected
    # A missing monitor falls back to the screen top without saving a new position.
    fallback, *_ = transaction(panel_x=100000, panel_y=100000, panel_h=100000)
    assert fallback.frameGeometry().top() == fallback.screen().geometry().top()
    assert fallback.height() <= max(fallback.minimumHeight(), fallback.screen().availableGeometry().height())


def test_unopened_settings_use_latest_committed_values(qt, tmp_path, monkeypatch):
    from livetranslate.ui.settings.panel import ControlPanel
    from PyQt6.QtWidgets import QTabWidget
    from PyQt6 import sip

    model = {"name": "First", "model": "first", "api_base": "http://localhost/v1", "api_key": "none"}
    svc = SettingsService(deepcopy(STARTUP_CONFIG), {
        "models": [model, {**model, "name": "Second", "model": "second"}],
        "translation_backend": "openai_compatible", "asr_language": "en",
        "target_language": "en",
    }, path=tmp_path / "settings.json")
    svc.initialize_effective()
    devices = Mock(return_value=[])
    monkeypatch.setattr(capture, "list_input_devices", devices)
    monkeypatch.setattr(capture, "list_output_devices", devices)
    panel = ControlPanel(deepcopy(STARTUP_CONFIG), settings_service=svc)
    try:
        svc.publish_initial()
        panel.switch_model_from_quick_controls("openai_compatible", 1)
        assert svc.commit_changes({"asr_language": "ja", "target_language": "zh-hant",
                                   "timeout": 47, "subtitle_mode": {"click_through": True}})
        devices.assert_not_called()
        assert not panel.findChildren(QTabWidget)
        assert svc.get("active_model") == 1

        panel.show()
        assert panel._tabs.count() == 6
        assert not hasattr(panel, "_asr_lang")
        assert panel._timeout_spin.value() == 47
        assert panel._subtitle_widget._click_through_check.isChecked()
        assert panel.get_draft_active_model()["model"] == "second"
        assert panel._draft_settings["target_language"] == "zh-hant"
        assert devices.call_count == 2
    finally:
        panel.close()
        sip.delete(panel)


def test_font_choices_load_once_on_show_and_commit_independently(qt, tmp_path, monkeypatch):
    from PyQt6 import sip
    from PyQt6.QtGui import QFontDatabase
    from livetranslate.ui.settings.panel import ControlPanel
    from livetranslate.ui.settings.crispasr_local import CrispASRLocalSettings

    font_names = ["Test Mono", "Test Sans", "Test Serif"]
    enumerate_fonts = Mock(return_value=font_names)
    monkeypatch.setattr(QFontDatabase, "families", enumerate_fonts)
    monkeypatch.setattr(CrispASRLocalSettings, "check_for_confirmation",
                        lambda self: self.confirmation_checked.emit(True))
    config = deepcopy(STARTUP_CONFIG)
    saved = {"translation_backend": "openai_compatible", "style": {"original_font_family": "Missing Font",
                       "translation_font_family": "Test Serif"}}
    path = tmp_path / "font-settings.json"
    svc = SettingsService(config, saved, path=path)
    panel = ControlPanel(config, settings_service=svc)
    restart = Mock()
    svc.restart_requested.connect(restart)
    try:
        svc.publish_initial()
        assert svc.get("ui_font_family") == "Segoe UI"
        # Model validation can construct Settings controls while still hidden.
        panel._reload_settings_controls()
        assert not panel.isVisible()
        enumerate_fonts.assert_not_called()

        panel.show()
        enumerate_fonts.assert_called_once_with()
        for combo in (panel._ui_font_combo, panel._orig_font_combo, panel._trans_font_combo):
            assert [combo.itemText(i) for i in range(len(font_names))] == font_names
        assert panel._ui_font_combo.currentText() == "Segoe UI"
        assert panel._orig_font_combo.currentText() == "Missing Font"
        panel._ui_font_combo.setCurrentText("Test Sans")
        panel.close()
        panel.show()
        assert panel._ui_font_combo.currentText() == "Segoe UI"
        panel._ui_font_combo.setCurrentText("Test Mono")
        panel._confirm_settings()
        committed = json.loads(path.read_text())
        assert committed["ui_font_family"] == "Test Mono"
        assert committed["style"]["original_font_family"] == "Missing Font"
        assert committed["style"]["translation_font_family"] == "Test Serif"
        restart.assert_not_called()

        panel.show()
        assert panel._ui_font_combo.currentText() == "Test Mono"
        enumerate_fonts.assert_called_once_with()
    finally:
        panel.close()
        sip.delete(panel)


@pytest.mark.parametrize("local_model", [None, PLAMO_8B_MODEL])
def test_startup_constructs_only_committed_translator(qt, monkeypatch, local_model):
    from livetranslate.translation import translator as module

    config = deepcopy(STARTUP_CONFIG)
    model = {"name": "Selected API", "model": "selected", "api_base": "http://localhost/v1",
             "api_key": "none", "context_turns": 5}
    saved = {"models": [model], "target_language": "en", "timeout": 47,
             "translation_backend": LOCAL_BACKEND if local_model else "openai_compatible"}
    if local_model:
        saved[LOCAL_BACKEND] = {"model": local_model}
    svc = SettingsService(config, saved)
    svc.initialize_effective()
    client_factory = Mock()
    monkeypatch.setattr(module, "make_api_client", client_factory)
    factory = Mock(wraps=module.Translator)
    monkeypatch.setattr(controller, "Translator", factory)
    monkeypatch.setattr(controller, "AudioCapture", Mock())
    monkeypatch.setattr(controller.LiveTranslateApp, "_configure_crispasr", Mock())
    app = controller.LiveTranslateApp(config)
    app.bind_settings(svc)
    factory.assert_not_called()
    svc.publish_initial()
    svc.publish_initial()
    factory.assert_called_once()
    effective = svc.active_model()
    assert app._translator._model == effective["model"]
    assert app._translator._target_language == svc.get("target_language")
    assert app._translator._timeout == 47
    if local_model:
        client_factory.assert_not_called()
        assert app._translator.uses_shared_source_history
    else:
        client_factory.assert_called_once()
        client_factory.return_value.copy.assert_not_called()
        assert app._translator._context_turns == 5


def test_quick_model_switch_does_not_silently_confirm_unrelated_draft(transaction, monkeypatch):
    from livetranslate.ui.message_box import SilentMessageBox

    panel, restart, applied, path = transaction(translation_backend=LOCAL_BACKEND)
    original_timeout = panel.settings_service.get("timeout")
    panel._timeout_spin.setValue(original_timeout + 1)
    question = Mock(return_value=SilentMessageBox.StandardButton.No)
    monkeypatch.setattr(SilentMessageBox, "question", question)
    panel.switch_model_from_quick_controls(LOCAL_BACKEND, HYMT_18B_MODELS[0])
    question.assert_called_once()
    assert path.read_text() == "{}"
    assert panel._timeout_spin.value() == original_timeout + 1
    restart.assert_not_called()
    question.return_value = SilentMessageBox.StandardButton.Yes
    panel.switch_model_from_quick_controls(LOCAL_BACKEND, HYMT_18B_MODELS[0])
    saved = json.loads(path.read_text())
    assert saved["timeout"] == original_timeout
    assert saved[LOCAL_BACKEND]["model"] == HYMT_18B_MODELS[0]
    restart.assert_called_once()


def test_cancel_pending_validation_cannot_commit(transaction, monkeypatch):
    p, restart, applied, path = transaction(translation_backend=LOCAL_BACKEND)
    probe = Mock()
    monkeypatch.setattr(p._local_translation, "check_for_confirmation", probe)
    local = p._local_translation
    local._context_turns.setValue(7)
    local._model_combo.setCurrentText(PLAMO_8B_MODEL)
    assert local.get_settings()["context_turns"] == 7
    p._confirm_settings()
    probe.assert_called_once()
    p.close()
    p._local_confirmation_checked(True)
    assert path.read_text() == "{}"
    restart.assert_not_called()
    applied.assert_not_called()


def test_glossary_refresh_and_rollback(transaction, tmp_path, monkeypatch):
    p, restart, applied, path = transaction(translation_backend=LOCAL_BACKEND)
    source = tmp_path / "terms.txt"
    source.write_text("a,b\n", encoding="utf-8")
    p._local_translation._glossary_edit.setText(str(source))
    output, json_export, hymt_export = (tmp_path / name for name in
                                       ("glossary_index.json", "glossary.json", "Hy-MT3_glossary.txt"))
    outputs = (output, json_export, hymt_export)
    assert not any(file.exists() for file in outputs)
    p._confirm_button.click()
    first = json.loads(path.read_text())
    first_terms = [{"source": "a", "target": "b"}]
    assert GlossaryIndex.load(output, first[LOCAL_BACKEND]["glossary_revision"]).match("a") == first_terms
    assert json.loads(json_export.read_text(encoding="utf-8")) == first_terms
    assert hymt_export.read_bytes() == b"a translates to b\n"
    original_outputs = [file.read_bytes() for file in outputs]
    p.show()
    source.write_text("a,c\n", encoding="utf-8")
    assert [file.read_bytes() for file in outputs] == original_outputs
    with monkeypatch.context() as m:
        m.setattr("livetranslate.config.settings._save_settings", Mock(return_value=False))
        p._confirm_button.click()
        assert [file.read_bytes() for file in outputs] == original_outputs
        assert json.loads(path.read_text()) == first
    p._confirm_button.click()
    second = json.loads(path.read_text())
    second_terms = [{"source": "a", "target": "c"}]
    assert GlossaryIndex.load(output, second[LOCAL_BACKEND]["glossary_revision"]).match("a") == second_terms
    assert json.loads(json_export.read_text(encoding="utf-8")) == second_terms
    assert hymt_export.read_bytes() == b"a translates to c\n"
    assert first[LOCAL_BACKEND]["glossary_revision"] != second[LOCAL_BACKEND]["glossary_revision"]
    p.show()
    hymt_export.unlink()
    p._confirm_button.click()
    assert hymt_export.read_bytes() == b"a translates to c\n"
    assert json.loads(path.read_text()) == second
    restart.assert_not_called()


def test_drafts_cancel_and_confirm_without_restarting(transaction, qt):
    p, restart, applied, path = transaction(translation_backend="openai_compatible")
    before = p.get_settings()
    assert {group: combo.currentText() for group, combo in p._asr_language_model_combos.items()} == {
        "ja": HAAS_ASR_MODEL, "other": ASR_DEFAULT,
    }
    assert p._asr_language_model_combos["other"].findText(HAAS_ASR_MODEL) == -1
    p._asr_language_model_combos["ja"].setCurrentText(ASR_DEFAULT)
    assert p._crispasr_local._vad_min_speech_duration_ms.value() == ASR_PARAMETER_DEFAULTS["vad_min_speech_duration_ms"]
    p._crispasr_local._vad_min_speech_duration_ms.setValue(150)
    p._timeout_spin.setValue(p._timeout_spin.value() + 1)
    p._prompt_edit.setPlainText("Unsaved prompt")
    p._crispasr_local._max_speech.setValue(6.5)
    QTest.qWait(700)
    assert p.get_settings() == before
    assert path.read_text() == "{}"
    applied.assert_not_called()
    p.close()
    p.show()
    qt.processEvents()
    p._collect_draft_settings()
    assert p._draft_settings == before

    assert p.settings_service.commit_changes({"asr_language": "en"})
    applied.reset_mock()
    assert p._crispasr_local._vad_min_speech_duration_ms.value() == ASR_PARAMETER_DEFAULTS["vad_min_speech_duration_ms"]
    p._crispasr_local._vad_min_speech_duration_ms.setValue(350)
    p._crispasr_local._max_speech.setValue(6.5)
    p._prompt_edit.setPlainText("Confirmed prompt")
    p._asr_language_model_combos["ja"].setCurrentText(ASR_DEFAULT)
    p._asr_language_model_combos["other"].setCurrentText("cohere-transcribe-2-nano")
    p._confirm_settings()
    saved = json.loads(path.read_text())
    assert saved["asr_language"] == "en"
    assert saved[ASR_LANGUAGE_MODELS_KEY] == {"ja": ASR_DEFAULT, "other": "cohere-transcribe-2-nano"}
    assert saved[CRISPASR_SETTINGS]["asr_model"] == ASR_DEFAULT
    assert saved[CRISPASR_SETTINGS]["max_speech"] == 6.5
    assert saved[CRISPASR_SETTINGS]["vad_min_speech_duration_ms"] == 350
    assert saved["translation_prompts"]["openai_compatible"] == "Confirmed prompt"
    restart.assert_not_called()
    applied.assert_called_once()
    p.show()
    qt.processEvents()
    assert p._asr_language_model_combos["other"].currentText() == "cohere-transcribe-2-nano"
    assert p._crispasr_local._max_speech.value() == 6.5
    assert p._crispasr_local._vad_min_speech_duration_ms.value() == 350
    p._crispasr_local._asr_combo.setCurrentText("haas-ja-v1.5")
    assert p._local_translation._flusher_url.text().endswith("/v1/chat/completions")
    assert p.get_settings()["asr_language"] == "en"  # Still a draft.
    p.close()
    p.show()
    qt.processEvents()
    assert p.get_settings()["asr_language"] == "en"
    p._crispasr_local._asr_combo.setCurrentText("haas-ja-v1.5")
    p._confirm_settings()
    saved = json.loads(path.read_text())
    assert saved[CRISPASR_SETTINGS]["asr_model"] == "haas-ja-v1.5"
    assert saved["asr_language"] == "ja"
    restart.assert_called_once()
    applied.assert_called_once()


def test_periodic_interval_settings_are_frame_aligned_and_bounded():
    from livetranslate.asr.crispasr import ASRSettings
    from livetranslate.config.normalize import startup_values

    for max_speech, interval, expected in [(8, 2048, 2048), (3, 2048, 1472),
                                          (8, 1000, 992), (.032, 2048, 32)]:
        raw = {"periodic_asr": True, "periodic_asr_parameters": {
            "max_speech": max_speech, "periodic_interval_ms": interval,
        }}
        normalized = startup_values({CRISPASR_SETTINGS: raw})[CRISPASR_SETTINGS]
        cfg = ASRSettings.from_settings(normalized, "ja")
        assert cfg.periodic_interval_ms == expected
        assert cfg.max_speech >= .064
        if expected != interval:
            with pytest.raises(ValueError):
                ASRSettings.from_settings(raw, "ja")


def test_periodic_asr_settings_preserve_both_modes_and_hide_timing_rows(transaction, qt):
    from livetranslate.asr.crispasr import ASRSettings
    from livetranslate.config.normalize import startup_values
    from livetranslate.subtitles.defaults import effective_subtitle_settings
    from livetranslate.ui.subtitle_window import SubtitleWindow

    panel, restart, _, path = transaction(
        crispasr_local={"max_speech": 6.5, "vad_min_silence_duration_ms": 400},
        subtitle_mode={"min_display_ms_short": 700, "min_display_ms_medium": 1200,
                       "min_display_ms_long": 2400},
    )
    local = panel._crispasr_local
    subtitle = panel._subtitle_widget
    assert not local._periodic_asr.isChecked()
    assert local._periodic_interval_row.isHidden()
    assert (local._max_speech.value(), local._vad_min_silence_duration_ms.value()) == (6.5, 400)
    assert all(not label.isHidden() and not spin.isHidden() for label, spin in subtitle._timing_controls)

    local._periodic_asr.setChecked(True)
    assert not local._periodic_interval_row.isHidden()
    assert local._periodic_interval_ms.value() == 2048
    assert local._periodic_interval_ms.maximum() == 4000
    assert local._periodic_interval_ms.singleStep() == 32
    local._periodic_interval_ms.setValue(1537)
    assert local._periodic_interval_ms.value() == 1536
    assert (local._max_speech.value(), local._vad_min_silence_duration_ms.value()) == (8, 1000)
    local._max_speech.setValue(3)
    assert local._periodic_interval_ms.maximum() == 1472
    assert local._periodic_interval_ms.value() == 1472
    local._max_speech.setValue(.032)
    assert local._max_speech.value() == .064
    assert local._periodic_interval_ms.maximum() == 32
    local._max_speech.setValue(8)
    local._periodic_interval_ms.setValue(1536)
    assert all(label.isHidden() and spin.isHidden() for label, spin in subtitle._timing_controls)
    local._max_speech.setValue(9)
    assert local._periodic_interval_ms.maximum() == 4480
    local._vad_min_silence_duration_ms.setValue(1100)
    panel._confirm_settings()

    saved = startup_values(json.loads(path.read_text()))
    settings = ASRSettings.from_settings(saved[CRISPASR_SETTINGS], "ja")
    assert settings.periodic_interval_ms == 1536
    assert settings.periodic_asr and (settings.max_speech, settings.min_silence_ms) == (9, 1100)
    window = SubtitleWindow(effective_subtitle_settings(saved))
    assert [window._get_min_display_ms({"": "a" * n}) for n in (1, 10, 100)] == [0, 0, 0]

    panel.show()
    qt.processEvents()
    local = panel._crispasr_local
    assert local._periodic_interval_ms.value() == 1536
    local._periodic_asr.setChecked(False)
    assert local._periodic_interval_row.isHidden()
    assert (local._max_speech.value(), local._vad_min_silence_duration_ms.value()) == (6.5, 400)
    assert all(not label.isHidden() and not spin.isHidden() for label, spin in panel._subtitle_widget._timing_controls)
    panel._confirm_settings()
    saved = startup_values(json.loads(path.read_text()))
    window.apply_settings(effective_subtitle_settings(saved))
    assert [window._get_min_display_ms({"": "a" * n}) for n in (1, 10, 100)] == [700, 1200, 2400]
    assert saved[CRISPASR_SETTINGS]["periodic_asr_parameters"] == {
        "max_speech": 9.0, "vad_min_silence_duration_ms": 1100, "periodic_interval_ms": 1536,
    }
    restart.assert_not_called()
    window.close()
    window.deleteLater()


@pytest.mark.parametrize("local_model", ["verified", "missing", "invalid"])
def test_japanese_source_switch_checks_downloads_and_uses_language_defaults(qt, service, tmp_path, monkeypatch, local_model):
    import hashlib
    from dataclasses import replace
    from types import SimpleNamespace

    from PyQt6.QtCore import QThreadPool
    from PyQt6.QtWidgets import QComboBox, QMenu, QWidget

    from livetranslate.ui import quick_selection
    from livetranslate.ui.settings import local_controls

    svc, path, _ = service
    original_model = "cohere-transcribe-2-nano" if local_model == "verified" else ASR_DEFAULT
    (tmp_path / quick_selection.ASR_MODELS[original_model].filename).touch()
    assert svc.commit_changes({CRISPASR_SETTINGS: {"asr_model": original_model, "model_path": str(tmp_path)},
                               ASR_LANGUAGE_MODELS_KEY: {"other": original_model},
                               "asr_language": "en"})
    # Treat this state as the result of the last managed startup.
    svc = SettingsService(deepcopy(STARTUP_CONFIG), json.loads(path.read_text()), path=path)
    svc.initialize_effective()
    restart = Mock()
    svc.restart_requested.connect(restart)

    data = b"GGUF test model"
    asset = replace(quick_selection.ASR_MODELS[HAAS_ASR_MODEL], sha256=hashlib.sha256(data).hexdigest())
    monkeypatch.setitem(quick_selection.ASR_MODELS, HAAS_ASR_MODEL, asset)
    model_path = tmp_path / asset.filename
    if local_model != "missing":
        model_path.write_bytes(data if local_model == "verified" else b"GGUF invalid model")

    buttons = quick_selection.SilentMessageBox.StandardButton
    prompt = Mock(return_value=buttons.Yes if local_model == "missing" else buttons.Ignore)
    monkeypatch.setattr(quick_selection.SilentMessageBox, "question", prompt)
    download = Mock(side_effect=lambda *_: model_path.write_bytes(data))
    monkeypatch.setattr(local_controls, "download_asset", download)

    parent = QWidget()
    panel = QWidget(parent)
    panel.confirm_model_switch = Mock(return_value=True)
    menu = QMenu(parent)
    combos = {key: QComboBox(parent) for key in ("asr_model", "translation_model", "asr_language", "target_language")}
    controls = quick_selection.QuickSelectionControls(
        svc, panel, SimpleNamespace(selection_combos=combos), menu, svc.commit_changes)

    def finish_verification():
        assert QThreadPool.globalInstance().waitForDone(3000)
        qt.processEvents()

    def choose_japanese_from_overlay():
        combo = combos["asr_language"]
        combo.setCurrentIndex(combo.findData("ja"))
        finish_verification()

    def choose_english_from_tray():
        next(action for action in controls.source_language.group.actions() if action.data() == "en").trigger()

    try:
        if local_model == "verified":
            combo = combos["asr_language"]
            combo.setCurrentIndex(combo.findData("ja"))
            choose_english_from_tray()
            finish_verification()
            assert svc.get("asr_language") == "en"
            assert svc.get(CRISPASR_SETTINGS)["asr_model"] == original_model
            restart.assert_not_called()
        choose_japanese_from_overlay()
        assert svc.get("asr_language") == "ja"
        if local_model == "invalid":
            assert svc.get(CRISPASR_SETTINGS)["asr_model"] == original_model
            restart.assert_not_called()
            choose_english_from_tray()
            choose_japanese_from_overlay()
            prompt.assert_called_once()
            download.assert_not_called()
            model_path.write_bytes(data)
            choose_english_from_tray()
            choose_japanese_from_overlay()
        elif local_model == "missing":
            prompt.assert_called_once()
            download.assert_called_once()
            assert download.call_args.args[:2] == (asset, tmp_path)
        else:
            prompt.assert_not_called()
            download.assert_not_called()

        assert svc.get(CRISPASR_SETTINGS)["asr_model"] == HAAS_ASR_MODEL
        assert combos["asr_model"].currentData() == ("asr", HAAS_ASR_MODEL)
        restart.assert_called_once()
        choose_english_from_tray()
        assert svc.get("asr_language") == "en"
        assert svc.get(CRISPASR_SETTINGS)["asr_model"] == original_model
        assert json.loads(path.read_text()) == svc.snapshot()
    finally:
        parent.deleteLater()


@pytest.mark.parametrize("haas", [False, True])
def test_app_startup_routes_model_and_language_changes_once(qt, tmp_path, monkeypatch, haas):
    path = tmp_path / "settings.json"
    model = {"name": "API", "model": "api", "api_base": "http://localhost/v1", "api_key": "none"}
    path.write_text(json.dumps({"translation_backend": "openai_compatible", "models": [model, {**model, "name": "PLaMo", "model": "plamo-3-translate-8b"}],
                               "active_model": 0, "target_language": "fa", "ui_lang": "en",
                               "asr_language": "en", CRISPASR_SETTINGS: {
                                   "asr_model": HAAS_ASR_MODEL if haas else ASR_DEFAULT,
                                   "model_path": str(tmp_path)}}))
    coordinator = None
    channel = nullcontext()
    if haas:
        from livetranslate.asr.local_settings import ASR_MODELS
        from livetranslate.launcher import SettingsCoordinator, LAUNCHED_ENV
        from livetranslate.config.ipc import SettingsChannel
        (tmp_path / ASR_MODELS[ASR_DEFAULT].filename).touch()
        coordinator = SettingsCoordinator({"saved": json.loads(path.read_text()), "exists": True})
        channel = SettingsChannel(coordinator.dispatch)
        monkeypatch.setenv(LAUNCHED_ENV, "1")
        for key, value in channel.environment().items():
            monkeypatch.setenv(key, value)
        monkeypatch.setattr(bootstrap_app, "_load_saved_settings",
                            Mock(side_effect=AssertionError("managed GUI must not read settings")))
    monkeypatch.setattr(bootstrap_app, "SETTINGS_FILE", path)
    monkeypatch.setattr(store, "SETTINGS_FILE", path)
    monkeypatch.setattr(bootstrap_app, "initialize_layout", Mock())
    monkeypatch.setattr(bootstrap_app, "setup_logging", Mock())
    monkeypatch.setattr(gui.signal, "signal", Mock())
    monkeypatch.setattr(gui.SilentMessageBox, "warning", Mock())
    monkeypatch.setattr(gui, "SilentTrayNotifications", Mock())
    monkeypatch.setattr(capture, "list_input_devices", lambda: [])
    monkeypatch.setattr(capture, "list_output_devices", lambda: [])
    monkeypatch.setattr(controller, "AudioCapture", Mock())
    monkeypatch.setattr(controller, "Translator", Mock())
    monkeypatch.setattr(controller.LiveTranslateApp, "_configure_crispasr", Mock())
    monkeypatch.setattr(controller.LiveTranslateApp, "start", Mock())
    monkeypatch.setattr(controller.LiveTranslateApp, "stop", Mock())

    widgets = {}
    for name in ("ControlPanel", "SubtitleOverlay", "SubtitleWindow", "QSystemTrayIcon"):
        factory = getattr(gui, name)
        def build(*args, _name=name, _factory=factory, **kwargs):
            obj = _factory(*args, **kwargs)
            widgets[_name] = obj
            return obj
        monkeypatch.setattr(gui, name, build)
    monkeypatch.setattr(gui, "QApplication", Mock(wraps=QApplication, return_value=qt))
    writes = Mock(wraps=store.atomic_text)
    monkeypatch.setattr(store, "atomic_text", writes)
    old_handlers = list(logging.getLogger().handlers)
    old_lang = get_lang()
    retained_actions = []

    def exercise():
        QTest.qWait(700)
        assert writes.call_count == 0
        panel = widgets["ControlPanel"]
        overlay = widgets["SubtitleOverlay"]
        subtitle = widgets["SubtitleWindow"]
        menu = widgets["QSystemTrayIcon"].contextMenu()
        retained_actions.extend(a for a in menu.actions()
                                if isinstance(a, gui.WindowVisibilityAction))
        handle = overlay._handle
        service = panel.settings_service
        asr = controller.LiveTranslateApp._configure_crispasr
        asr.assert_called_once()
        asr_menu = next(action.menu() for action in menu.actions()
                        if action.text() == t("tray_menu_asr_lang"))
        expected = "ja" if haas else "en"
        assert handle._source_lang.currentData() == service.snapshot()["asr_language"] == expected
        assert handle._source_lang.isEnabled()
        from PyQt6.QtWidgets import QTabWidget
        assert not panel.findChildren(QTabWidget)
        assert not panel.isVisible()
        controller.Translator.assert_called_once()
        assert controller.Translator.call_args.kwargs["model"] == "api"
        for action in asr_menu.actions():
            code = action.text().split(" - ", 1)[0]
            assert action.isEnabled()
            assert action.isChecked() == (code == expected)
        def verify_quick_selectors():
            for key, title in (
                    ("asr_model", "tray_menu_asr_model"),
                    ("translation_model", "tray_menu_translation_model"),
                    ("asr_language", "tray_menu_asr_lang"),
                    ("target_language", "tray_menu_target_lang")):
                combo = overlay.selection_combos[key]
                choices = next(a.menu() for a in menu.actions() if a.text() == t(title))
                assert [(combo.itemText(i), combo.itemData(i),
                         combo.model().item(i).isEnabled()) for i in range(combo.count())] == [
                    (a.text(), a.data(), a.isEnabled()) for a in choices.actions()]
                assert [a.data() for a in choices.actions() if a.isChecked()] == [combo.currentData()]

        verify_quick_selectors()

        # Shared header actions use the same QAction instances as the tray.
        from PyQt6.QtWidgets import QCheckBox
        from PyQt6.QtGui import QDesktopServices
        from PyQt6.QtCore import Qt
        from livetranslate.ui import overlay as overlay_module
        from livetranslate.config.defaults import OVERLAY_DEFAULTS
        buttons = handle._action_buttons
        def menu_action(key):
            return next(a for a in menu.actions() if a.text() == t(key))

        for key, label in (("hide", "tray_hide_overlay"), ("subtitle", "subwin_show"),
                           ("settings", "tray_show_panel"), ("glossary", "tray_glossary"),
                           ("quit", "quit")):
            assert buttons[key]._action is menu_action(label)
        assert buttons["glossary"].x() > buttons["settings"].x()
        assert buttons["glossary"].x() < buttons["quit"].x()

        # Exercise Settings and Glossary, including the actual existing
        # navigation/open-file path, without launching an external application.
        settings_action = menu_action("tray_show_panel")
        buttons["settings"].click()
        assert panel.isVisible() and settings_action.isChecked()
        assert panel._tabs.count() == 6
        assert not hasattr(panel, "_asr_lang")
        settings_action.trigger()
        assert not panel.isVisible() and not settings_action.isChecked()
        settings_action.trigger()
        assert panel.isVisible() and settings_action.isChecked()
        glossary = tmp_path / "terms.txt"
        glossary.write_text("test = term", encoding="utf-8")
        panel._local_translation._glossary_edit.setText(str(glossary))
        opener = Mock(return_value=True)
        monkeypatch.setattr(QDesktopServices, "openUrl", opener)
        for trigger in (buttons["glossary"].click, menu_action("tray_glossary").trigger):
            trigger()
            QTest.qWait(10)
            assert panel._tabs.currentWidget() is panel._translation_tab
            opener.assert_called_once()
            assert opener.call_args.args[0].toLocalFile() == str(glossary)
            opener.reset_mock()
        buttons["settings"].click()
        assert not panel.isVisible()

        # Hide/show is one window action and the existing hint is sent once.
        hide = buttons["hide"]._action
        buttons["hide"].click()
        assert not overlay.isVisible() and hide.text() == t("tray_show_overlay")
        hide.trigger()
        assert overlay.isVisible() and hide.text() == t("tray_hide_overlay")
        hide.trigger()
        assert not overlay.isVisible()
        hide.trigger()
        assert overlay.isVisible()
        assert sum(call.args[1] == t("hide_tray_hint") for call
                   in gui.SilentTrayNotifications.return_value.show_message.call_args_list) == 1

        # Click-through uses the Windows native boundary; the Qt toggle and
        # action sharing below are exercised on every platform.
        monkeypatch.setattr(overlay_module.ctypes, "windll",
                            Mock(user32=Mock(GetWindowLongW=Mock(return_value=0))), raising=False)
        options = menu_action("tray_menu_overlay").menu()
        assert options.actions() == list(overlay.option_actions.values())
        checks = {check.text(): check for check in handle.findChildren(QCheckBox)}
        for key, action in overlay.option_actions.items():
            check = checks[action.text()]
            initial = OVERLAY_DEFAULTS[key]
            assert check.isChecked() == action.isChecked() == initial
            toggled = Mock()
            action.toggled.connect(toggled)
            check.click()
            assert check.isChecked() == action.isChecked() == (not initial)
            toggled.assert_called_once_with(not initial)
            if key == "click_through":
                assert overlay._click_through == (not initial)
            elif key == "topmost":
                assert bool(overlay.windowFlags() & Qt.WindowType.WindowStaysOnTopHint) == (not initial)
            elif key == "auto_scroll":
                assert handle.auto_scroll == (not initial)
            elif key == "taskbar":
                assert (overlay.windowType() == Qt.WindowType.Tool) == initial
            toggled.reset_mock()
            action.trigger()
            assert check.isChecked() == action.isChecked() == initial
            toggled.assert_called_once_with(initial)
            action.toggled.disconnect(toggled)
        overlay._pos_save_timer.stop()
        writes.assert_not_called()

        assert handle._source_lang.y() == handle._asr_model_combo.y()
        assert handle._target_lang.y() == handle._model_combo.y()
        assert handle._source_lang.y() < handle._target_lang.y()
        assert handle._source_lang.x() < handle._asr_model_combo.x()
        assert handle._target_lang.x() < handle._model_combo.x()
        writes.reset_mock()

        handle._model_combo.setCurrentIndex(handle._model_combo.findText("API: PLaMo"))
        writes.assert_called_once()
        assert service.snapshot()["active_model"] == 1
        assert handle._target_lang.currentData() == service.snapshot()["target_language"] == "en"
        verify_quick_selectors()

        writes.reset_mock()
        target_menu = next(action.menu() for action in menu.actions()
                           if action.text() == t("tray_menu_target_lang"))
        ja = next(action for action in target_menu.actions() if action.text().startswith("ja - "))
        ja.trigger()
        writes.assert_called_once()
        assert handle._target_lang.currentData() == json.loads(path.read_text())["target_language"] == "ja"
        verify_quick_selectors()

        writes.reset_mock()
        show_subtitle = next(a for a in menu.actions() if a.text() == t("subwin_show"))
        show_subtitle.trigger()
        writes.assert_called_once()
        assert subtitle.isVisible()
        assert show_subtitle.isChecked()
        subtitle_button = buttons["subtitle"]
        active_style = subtitle_button.styleSheet()
        assert "rgba(80,180,80" in active_style

        # Overlay click dispatches through the same action and saves once.
        writes.reset_mock()
        subtitle_button.click()
        writes.assert_called_once()
        assert not subtitle.isVisible() and not show_subtitle.isChecked()
        assert "rgba(80,180,80" not in subtitle_button.styleSheet()
        writes.reset_mock()
        subtitle_button.click()
        writes.assert_called_once()
        assert subtitle.isVisible() and show_subtitle.isChecked()
        assert subtitle_button.styleSheet() == active_style

        # Both entry points must restore committed state if saving fails.
        before = service.snapshot()
        for trigger in (subtitle_button.click, show_subtitle.trigger):
            writes.reset_mock()
            writes.side_effect = OSError("read-only")
            trigger()
            writes.assert_called_once()
            assert service.snapshot() == before
            assert subtitle.isVisible() and show_subtitle.isChecked()
            assert subtitle_button.styleSheet() == active_style
        writes.side_effect = None

        before = service.snapshot()
        writes.reset_mock()
        writes.side_effect = OSError("read-only")
        handle._model_combo.setCurrentIndex(handle._model_combo.findText("API: API"))
        writes.assert_called_once()
        assert handle._model_combo.currentData() == ("openai_compatible", 1)
        assert handle._target_lang.currentData() == "ja"
        assert service.snapshot() == before == json.loads(path.read_text())
        verify_quick_selectors()
        asr.assert_called_once()
        writes.side_effect = None
        writes.reset_mock()
        handle._target_lang.setCurrentIndex(handle._target_lang.findData("zh-hant"))
        writes.assert_called_once()
        assert service.get("target_language") == "zh-hant"
        verify_quick_selectors()
        writes.reset_mock()
        handle._source_lang.setCurrentIndex(handle._source_lang.findData("es"))
        writes.assert_called_once()
        saved = json.loads(path.read_text())
        assert saved["asr_language"] == "es"
        assert saved[CRISPASR_SETTINGS]["asr_model"] == ASR_DEFAULT
        verify_quick_selectors()
        if coordinator is not None:
            assert coordinator.bootstrap["saved"] == saved
            assert coordinator.revision == service.revision
            assert coordinator.restart
        return 0

    monkeypatch.setattr(qt, "exec", exercise)
    try:
        with channel:
            with pytest.raises(SystemExit) as result:
                bootstrap_app.main()
            assert result.value.code == 0
    finally:
        # Production teardown, not test cleanup, must detach the filters.
        from PyQt6 import sip
        assert all(sip.isdeleted(action) or action._window is None
                   for action in retained_actions)
        assert all(handler in old_handlers for handler in logging.getLogger().handlers)
        for name, widget in widgets.items():
            widget.blockSignals(True)
            if name == "QSystemTrayIcon":
                widget.hide()
            else:
                if name == "SubtitleOverlay":
                    widget._pos_save_timer.stop()
                widget.close()
        for handler in logging.getLogger().handlers[:]:
            if handler not in old_handlers:
                logging.getLogger().removeHandler(handler)
        set_lang(old_lang)



@pytest.mark.parametrize("change", [
    "asr_and_same_translate", "same_translate", "tray_translate",
    "overlay_asr", "tray_cancel_translate",
])
def test_managed_settings_restart_tears_down_qt(qt, tmp_path, monkeypatch, change):
    """Exercise Confirm from the asynchronous local validation callback,
    including the real Qt exit code and tray action cleanup.
    """
    from PyQt6 import sip
    from PyQt6.QtCore import QTimer
    from livetranslate.config.ipc import SettingsChannel
    from livetranslate.launcher import SettingsCoordinator, LAUNCHED_ENV, RESTART_EXIT_CODE
    from livetranslate.translation.local.catalog import PLAMO_MODEL, MODEL_ASSETS
    from livetranslate.asr.local_settings import ASR_MODELS, VAD_MODELS
    from livetranslate.ui.settings.crispasr_local import CrispASRLocalSettings
    from livetranslate.ui.settings.translation_local import LocalTranslationSettings
    from livetranslate.ui.settings.runtime_validation import RuntimeProbe, RuntimeStatus

    from_overlay = change.startswith("overlay_")
    if from_overlay:
        change = change.replace("overlay_", "tray_", 1)

    saved = {"translation_backend": LOCAL_BACKEND, "ui_lang": "en",
             LOCAL_BACKEND: {"model": PLAMO_MODEL},
             CRISPASR_SETTINGS: {"asr_model": "cohere-transcribe-2"}}
    if change.startswith("tray_"):
        models_dir = tmp_path / "models"
        models_dir.mkdir()
        saved[LOCAL_BACKEND]["model_path"] = str(models_dir)
        saved[CRISPASR_SETTINGS].update(model_path=str(models_dir), vad_model_path=str(models_dir))
        excluded = (ASR_MODELS["haas-ja-v1.5"].filename if change == "tray_missing_asr"
                    else HYMT_18B_MODELS[0] if change in ("tray_missing_translate", "tray_cancel_translate")
                    else None)
        for asset in (*ASR_MODELS.values(), *VAD_MODELS.values(), *MODEL_ASSETS.values()):
            if asset.filename != excluded:
                (models_dir / asset.filename).touch()
    path = tmp_path / "settings.json"
    path.write_text(json.dumps(saved))
    coordinator = SettingsCoordinator({"saved": saved, "exists": True})
    channel = SettingsChannel(coordinator.dispatch)
    monkeypatch.setenv(LAUNCHED_ENV, "1")
    for key, value in channel.environment().items():
        monkeypatch.setenv(key, value)
    monkeypatch.setattr(bootstrap_app, "_load_saved_settings",
                        Mock(side_effect=AssertionError("managed GUI must not read settings")))
    monkeypatch.setattr(store, "SETTINGS_FILE", path)
    monkeypatch.setattr(bootstrap_app, "initialize_layout", Mock())
    monkeypatch.setattr(bootstrap_app, "setup_logging", Mock())
    monkeypatch.setattr(gui.signal, "signal", Mock())
    monkeypatch.setattr(gui.SilentMessageBox, "warning", Mock())
    monkeypatch.setattr(capture, "list_input_devices", lambda: [])
    monkeypatch.setattr(capture, "list_output_devices", lambda: [])
    monkeypatch.setattr(controller, "AudioCapture", Mock())
    monkeypatch.setattr(controller, "Translator", Mock())
    monkeypatch.setattr(controller.LiveTranslateApp, "_configure_crispasr", Mock())
    monkeypatch.setattr(controller.LiveTranslateApp, "start", Mock())
    stop = Mock()
    monkeypatch.setattr(controller.LiveTranslateApp, "stop", stop)
    monkeypatch.setattr(gui, "QApplication", Mock(wraps=QApplication, return_value=qt))

    # Replace only the native version/assets checks, retaining the asynchronous
    # confirmation and its real panel/service/IPC transaction.
    def probe_ok(probe):
        probe.cancel()
        generation = probe.generation
        QTimer.singleShot(0, lambda: probe._on_result(RuntimeStatus(True, "green", "ready"))
                          if probe.generation == generation else None)

    monkeypatch.setattr(RuntimeProbe, "check", probe_ok)
    downloads = []
    if change.startswith("tray_"):
        def download(widget, asset, field):
            panel = widgets["ControlPanel"]
            downloads.append(asset.filename)
            try:
                assert panel.isVisible()
                assert panel._tabs.currentIndex() == (0 if change.endswith("asr") else 1)
                assert coordinator.revision == 0
                writes.assert_not_called()
                assert gui.SilentMessageBox.warning.called
                if change != "tray_cancel_translate":
                    (widget._directory(field) / asset.filename).touch()
            except BaseException as error:
                failures.append(error)
        for widget in (CrispASRLocalSettings, LocalTranslationSettings):
            monkeypatch.setattr(widget, "_show_download", download)
    else:
        for widget in (CrispASRLocalSettings, LocalTranslationSettings):
            monkeypatch.setattr(widget, "_missing_model_targets", lambda self: ())

    widgets = {}
    for name in ("ControlPanel", "SubtitleOverlay", "SubtitleWindow", "QSystemTrayIcon"):
        factory = getattr(gui, name)

        def build(*args, _name=name, _factory=factory, **kwargs):
            obj = _factory(*args, **kwargs)
            widgets[_name] = obj
            return obj

        monkeypatch.setattr(gui, name, build)

    root = logging.getLogger()
    old_handlers = list(root.handlers)
    old_lang = get_lang()
    actions, failures, menus = [], [], []
    writes = Mock(wraps=store.atomic_text)
    monkeypatch.setattr(store, "atomic_text", writes)

    def exercise():
        try:
            panel = widgets["ControlPanel"]
            menu = widgets["QSystemTrayIcon"].contextMenu()
            menus.append(menu)
            actions.extend(a for a in menu.actions() if isinstance(a, gui.WindowVisibilityAction))
            overlay_key = "tray_hide_overlay" if widgets["SubtitleOverlay"].isVisible() else "tray_show_overlay"
            assert {a.text() for a in actions} == {t(overlay_key), t("tray_show_panel")}
            assert all(a.text() != "Show Log" for a in menu.actions())
            if change.startswith("tray_"):
                assert not panel.isVisible()
                assert panel._tabs is None
                asr_menu = next(a.menu() for a in menu.actions() if a.text() == t("tray_menu_asr_model"))
                trans_menu = next(a.menu() for a in menu.actions() if a.text() == t("tray_menu_translation_model"))
                assert {a.text() for a in asr_menu.actions()} == set(ASR_MODELS)
                assert set(MODEL_ASSETS) <= {a.text() for a in trans_menu.actions()}
                assert [a.text() for a in asr_menu.actions() if a.isChecked()] == ["cohere-transcribe-2"]
                assert [a.text() for a in trans_menu.actions() if a.isChecked()] == [PLAMO_MODEL]
                choices = asr_menu if change.endswith("asr") else trans_menu
                selected = "haas-ja-v1.5" if change.endswith("asr") else HYMT_18B_MODELS[0]
                overlay = widgets["SubtitleOverlay"]
                combo = overlay.selection_combos["asr_model" if change.endswith("asr") else "translation_model"]
                assert [(combo.itemText(i), combo.itemData(i)) for i in range(combo.count())] == [
                    (a.text(), a.data()) for a in choices.actions()]
                action = next(a for a in choices.actions() if a.text() == selected)
                if from_overlay:
                    combo.setCurrentIndex(combo.findText(action.text()))
                else:
                    action.trigger()
                assert combo.currentText() == ("cohere-transcribe-2" if change.endswith("asr") else PLAMO_MODEL)
                assert not panel.isVisible()
                assert [a.text() for a in choices.actions() if a.isChecked()] == [
                    "cohere-transcribe-2" if change.endswith("asr") else PLAMO_MODEL]
                writes.assert_not_called()
                if change == "tray_cancel_translate":
                    cancel_driver.start(20)
                return
            panel.show()
            assert all(a.isChecked() for a in actions if a.isCheckable())
            if change.startswith("asr"):
                panel._crispasr_local._asr_combo.setCurrentText("haas-ja-v1.5")
            if change != "asr":
                panel._tabs.setCurrentWidget(panel._translation_tab)
                combo = panel._local_translation._model_combo
                if change == "translate":
                    combo.setCurrentText(HYMT_18B_MODELS[0])
                else:
                    # Selecting the current item emits activated but not
                    # currentTextChanged, just like a user reselecting it.
                    combo.activated.emit(combo.currentIndex())
            panel._confirm_button.click()
            if change == "same_translate":
                QTimer.singleShot(100, finish_noop)
        except BaseException as error:
            failures.append(error)
            qt.exit(99)

    def finish_noop():
        try:
            assert not widgets["ControlPanel"].isVisible()
            writes.assert_not_called()
            assert coordinator.revision == 0
            if change == "same_translate":
                widgets["SubtitleOverlay"]._handle._action_buttons["quit"].click()
            else:
                quit_action = next(a for a in widgets["QSystemTrayIcon"].contextMenu().actions()
                                   if a.text() == t("quit"))
                quit_action.trigger()
        except BaseException as error:
            failures.append(error)
            qt.exit(99)

    def finish_cancel():
        try:
            panel = widgets["ControlPanel"]
            if panel._confirmation_pending:
                # Runtime recheck is asynchronous; wait for the completed
                # confirmation instead of assuming a fixed wall-clock delay.
                cancel_driver.start(20)
                return
            assert panel.isVisible()
            assert panel._confirm_button.isEnabled()
            assert panel._local_translation.selected_model() == HYMT_18B_MODELS[0]
            assert panel.settings_service.get(LOCAL_BACKEND)["model"] == PLAMO_MODEL
            assert widgets["SubtitleOverlay"].selection_combos["translation_model"].currentData() == (LOCAL_BACKEND, PLAMO_MODEL)
            trans_menu = next(a.menu() for a in menus[0].actions() if a.text() == t("tray_menu_translation_model"))
            assert [a.data() for a in trans_menu.actions() if a.isChecked()] == [(LOCAL_BACKEND, PLAMO_MODEL)]
            panel.close()
            finish_noop()
        except BaseException as error:
            failures.append(error)
            qt.exit(99)

    # The session QApplication is reused in pytest, but this is its actual
    # event loop. A watchdog makes a missed restart fail instead of hanging.
    driver = QTimer()
    driver.setSingleShot(True)
    driver.timeout.connect(exercise)
    watchdog = QTimer()
    watchdog.setSingleShot(True)
    watchdog.timeout.connect(lambda: qt.exit(98))
    cancel_driver = QTimer()
    cancel_driver.setSingleShot(True)
    cancel_driver.timeout.connect(finish_cancel)
    driver.start(250)
    watchdog.start(5000)
    try:
        with channel:
            with pytest.raises(SystemExit) as result:
                bootstrap_app.main()
        assert not failures, failures
        restart = change not in ("same_translate", "tray_cancel_translate")
        if change.startswith("tray_"):
            expected_downloads = (
                [ASR_MODELS["haas-ja-v1.5"].filename] if change == "tray_missing_asr"
                else [HYMT_18B_MODELS[0]] if change in ("tray_missing_translate", "tray_cancel_translate")
                else [])
            assert downloads == expected_downloads
        assert result.value.code == (RESTART_EXIT_CODE if restart else 0)
        stop.assert_called_once()
        assert root.handlers == old_handlers
        assert widgets["QSystemTrayIcon"].contextMenu() is None
        assert not widgets["QSystemTrayIcon"].isVisible()
        assert not widgets["ControlPanel"].isVisible()
        assert all(a._window is None for a in actions)
        # Force the original dangerous ownership order: the menu dies before
        # its former watched window receives another Show/Hide event.
        sip.delete(menus[0])
        widgets["ControlPanel"].show()
        widgets["ControlPanel"].hide()
        if restart:
            writes.assert_called_once()
            committed = json.loads(path.read_text())
            assert coordinator.restart and coordinator.bootstrap["saved"] == committed
            assert committed[LOCAL_BACKEND]["model"] == (
                HYMT_18B_MODELS[0] if change in ("translate", "tray_translate", "tray_missing_translate") else PLAMO_MODEL)
            assert committed[CRISPASR_SETTINGS]["asr_model"] == (
                "haas-ja-v1.5" if change.startswith("asr") or change.endswith("_asr") else "cohere-transcribe-2")
    finally:
        driver.stop()
        watchdog.stop()
        cancel_driver.stop()
        for action in actions:
            if not sip.isdeleted(action):
                action.detach()
        for name, widget in widgets.items():
            widget.blockSignals(True)
            if name == "QSystemTrayIcon":
                widget.hide()
            else:
                if name == "SubtitleOverlay":
                    widget._pos_save_timer.stop()
                widget.close()
        for handler in root.handlers[:]:
            if handler not in old_handlers:
                root.removeHandler(handler)
                handler.close()
        set_lang(old_lang)


@pytest.mark.parametrize("engine", ["crispasr", "llama"])
def test_runtime_confirmation_downloads_rechecks_and_cancels(qt, tmp_path, monkeypatch, engine):
    """Confirm must not accept missing assets, loop downloads or consume a stale probe."""
    import sys
    from PyQt6.QtCore import QProcess
    from PyQt6.QtTest import QSignalSpy
    from livetranslate.asr.local_settings import (
        ASR_MODELS, VAD_MODELS, CRISPASR_EXECUTABLE, CRISPASR_VERSION,
    )
    from livetranslate.translation.local.catalog import LLAMA_EXECUTABLE, MIN_LLAMA_BUILD
    from livetranslate.translation.local.config import LLAMA_SERVER_EXECUTABLE
    from livetranslate.ui.settings.crispasr_local import CrispASRLocalSettings
    from livetranslate.ui.settings.translation_local import LocalTranslationSettings
    from livetranslate.ui.settings import runtime_validation

    runtime = tmp_path / "runtime"
    models = tmp_path / "models"
    runtime.mkdir()
    models.mkdir()
    if engine == "crispasr":
        executable = CRISPASR_EXECUTABLE
        version = ".".join(map(str, CRISPASR_VERSION))
        good_output, old_output = f"version: {version}", "version: 0.0.1"
        major, minor, patch = CRISPASR_VERSION
        new_output = f"=== build info ===\n  version       : {major}.{minor}.{patch + 1}"
        widget = CrispASRLocalSettings({"crispasr_path": str(runtime),
                                        "model_path": str(models), "vad_model_path": str(models)})
        filenames = (ASR_MODELS[widget._asr_combo.currentText()].filename,
                     VAD_MODELS[widget._vad_combo.currentText()].filename)
        model_actions = ("_download_asr", "_download_vad")
        missing_key = "crispasr_missing"
    else:
        executable = LLAMA_EXECUTABLE
        good_output, old_output = f"build {MIN_LLAMA_BUILD}", f"build {MIN_LLAMA_BUILD - 1}"
        new_output = f"version: {MIN_LLAMA_BUILD + 1} (abcdef0)"
        widget = LocalTranslationSettings({"llama_path": str(runtime), "model_path": str(models)})
        filenames = (widget.selected_model(),)
        model_actions = ("_download_model",)
        # CLI exists but companion server is missing.
        (runtime / executable).touch()
        missing_key = "local_llama_server_missing"

    output = good_output
    delay = 0
    probes = []

    class VersionProcess(QProcess):
        def start(self, program, arguments):
            assert program == str(runtime / executable)
            assert arguments == ["--version"]
            probes.append(program)
            # Real Qt process/event lifecycle, without native Windows binaries.
            super().start(sys.executable, ["-c",
                f"import time; time.sleep({delay}); print({output!r})"])

    monkeypatch.setattr(runtime_validation, "QProcess", VersionProcess)
    warning = Mock()
    monkeypatch.setattr(runtime_validation.SilentMessageBox, "warning", warning)
    checked = QSignalSpy(widget.confirmation_checked)
    calls = []

    def install_runtime():
        calls.append("runtime")
        (runtime / executable).touch()
        if engine == "llama":
            (runtime / LLAMA_SERVER_EXECUTABLE).touch()

    def install_model(filename):
        calls.append(filename)
        (models / filename).touch()

    def confirm(expected):
        count = len(checked)
        widget.check_for_confirmation()
        if len(checked) == count:
            assert checked.wait(5000)
        assert len(checked) == count + 1 and checked[-1] == [expected]

    try:
        # A canceled download is attempted only once, even on synchronous
        # path failure. Missing files must not start the process.
        monkeypatch.setattr(widget, "_choose_runtime", Mock())
        confirm(False)
        widget._choose_runtime.assert_called_once()
        assert not probes
        assert widget._runtime_light.toolTip() == t(missing_key)

        # Cancel from inside the warning's nested event loop: no download or
        # revalidation may proceed after the confirmation is canceled.
        widget._choose_runtime.reset_mock()
        warning.side_effect = lambda *_: widget.cancel_confirmation()
        confirm(False)
        widget._choose_runtime.assert_not_called()
        warning.side_effect = None

        # Each missing target is downloaded and validated again. ASR and VAD
        # have the same dialog title but must be handled independently.
        monkeypatch.setattr(widget, "_choose_runtime", install_runtime)
        for action, filename in zip(model_actions, filenames):
            monkeypatch.setattr(widget, action, lambda filename=filename: install_model(filename))
        confirm(True)
        assert calls == ["runtime", *filenames]
        assert all((models / name).exists() for name in filenames)
        assert len(probes) == 1 + len(filenames)

        # A newer build passes Confirm with the same status light as the minimum.
        ready_color = widget._runtime_light.styleSheet()
        monkeypatch.setattr(widget, "_choose_runtime", Mock())
        warning.reset_mock()
        output = new_output
        confirm(True)
        assert widget._runtime_light.styleSheet() == ready_color
        widget._choose_runtime.assert_not_called()
        warning.assert_not_called()

        output = old_output
        confirm(engine == "llama")
        if engine == "crispasr":
            widget._choose_runtime.assert_called_once()
        else:
            widget._choose_runtime.assert_not_called()

        # Timeout must resolve Confirm rather than leave a process pending.
        output, delay = good_output, 2
        monkeypatch.setattr(runtime_validation, "PROBE_TIMEOUT_MS", 50)
        confirm(False)
        assert not widget._confirmation_active

        # Cancellation while the process is active must not later allow Confirm.
        monkeypatch.setattr(runtime_validation, "PROBE_TIMEOUT_MS", 5000)
        count = len(checked)
        widget.check_for_confirmation()
        widget.cancel_confirmation()
        assert len(checked) == count + 1 and checked[-1] == [False]
        delay = 0
        confirm(True)
        QTest.qWait(100)
        assert len(checked) == count + 2
    finally:
        widget.cancel_confirmation()
        widget.deleteLater()
        qt.processEvents()


@pytest.mark.parametrize("when", ["starting", "shutdown_running"])
def test_settings_version_probe_survives_widget_teardown(qt, tmp_path, monkeypatch, when):
    """Deleting settings during --version must not destroy a live QProcess."""
    import sys
    from PyQt6 import sip
    from PyQt6.QtCore import QProcess, qInstallMessageHandler
    from livetranslate.asr.local_settings import CRISPASR_EXECUTABLE
    from livetranslate.ui.settings.crispasr_local import CrispASRLocalSettings
    from livetranslate.ui.settings import runtime_validation

    (tmp_path / CRISPASR_EXECUTABLE).touch()
    results = Mock()
    messages = []
    previous_handler = qInstallMessageHandler(lambda _, __, msg: messages.append(msg))

    class SlowVersionProcess(QProcess):
        def start(self, program, arguments):
            super().start(sys.executable, ["-c", "import time; time.sleep(5)"])

    monkeypatch.setattr(runtime_validation, "QProcess", SlowVersionProcess)
    widget = CrispASRLocalSettings({"crispasr_path": str(tmp_path)})
    probe = widget._runtime_probe
    probe._on_result = results
    try:
        probe.check()
        process = probe._process
        assert process is not None
        if when in ("running", "shutdown_running"):
            assert process.waitForStarted(3000)
            assert process.state() == QProcess.ProcessState.Running
        if when.startswith("shutdown_"):
            runtime_validation.RuntimeProbe.shutdown_all()
        else:
            # The old tab can be destroyed without receiving another Hide event.
            sip.delete(widget)
        for _ in range(300):
            if sip.isdeleted(process) or process.state() == QProcess.ProcessState.NotRunning:
                break
            QTest.qWait(10)
        assert sip.isdeleted(process) or process.state() == QProcess.ProcessState.NotRunning
        QTest.qWait(30)
        results.assert_not_called()
        assert probe._process is None
        assert not any("QProcess: Destroyed while process" in msg for msg in messages)
    finally:
        if not sip.isdeleted(widget):
            sip.delete(widget)
        runtime_validation.RuntimeProbe.shutdown_all()
        qInstallMessageHandler(previous_handler)


