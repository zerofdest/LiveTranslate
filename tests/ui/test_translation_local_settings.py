"""Regression tests for local translation configuration."""

import os

import pytest

from livetranslate.translation.local.config import LOCAL_BACKEND, server_command


def test_context_turns_does_not_change_server_command():
    settings = {"translation_backend": LOCAL_BACKEND, LOCAL_BACKEND: {}}
    original = server_command(settings)
    settings[LOCAL_BACKEND]["context_turns"] = 5
    assert server_command(settings) == original
    assert "--context-turns" not in original
    assert "--context" not in original


@pytest.fixture(scope="module")
def qt():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    pytest.importorskip("PyQt6")
    from PyQt6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


def test_local_context_field_order_and_default(qt):
    from PyQt6.QtWidgets import QFormLayout
    from livetranslate.ui.settings.translation_local import LocalTranslationSettings
    from livetranslate.i18n import t

    panel = LocalTranslationSettings({})
    form = next(
        layout for layout in panel.findChildren(QFormLayout)
        if layout.getWidgetPosition(panel._ctx_size)[0] >= 0
    )
    context_row, _ = form.getWidgetPosition(panel._context_turns)
    ctx_row, _ = form.getWidgetPosition(panel._ctx_size)
    assert context_row + 1 == ctx_row
    assert form.labelForField(panel._context_turns).text() == t("label_context_turns")
    assert panel._context_turns.toolTip() == t("context_turns_hint")
    assert panel._context_turns.minimum() == 0
    assert panel._context_turns.maximum() == 20
    assert panel._context_turns.value() == 3
    assert panel.get_settings()["context_turns"] == 3
    panel.close()


def test_local_steps_and_context_round_trip(qt):
    from livetranslate.ui.settings.translation_local import LocalTranslationSettings

    panel = LocalTranslationSettings({"context_turns": 3, "ctx_size": 768, "n_predict": 384})
    assert panel._context_turns.singleStep() == 1
    assert panel._ctx_size.singleStep() == 128
    assert panel._n_predict.singleStep() == 64
    panel._context_turns.stepUp()
    panel._ctx_size.stepUp()
    panel._n_predict.stepUp()
    saved = panel.get_settings()
    assert saved["context_turns"] == 4
    assert saved["ctx_size"] == 896
    assert saved["n_predict"] == 448
    restored = LocalTranslationSettings(saved)
    assert restored.get_settings() == saved
    restored._ctx_size.stepDown()
    restored._n_predict.stepDown()
    assert restored._ctx_size.value() == 768
    assert restored._n_predict.value() == 384
    restored._n_predict.setValue(-2)
    assert restored._n_predict.value() == -2
    restored._n_predict.setValue(-1)
    assert restored._n_predict.value() == -1
    restored._ctx_size.setValue(777)
    assert restored._ctx_size.value() == 777
    panel.close()
    restored.close()


@pytest.mark.parametrize("parallel", [-1, 1, 2, 8])
def test_server_respects_parallel_slots(parallel):
    settings = {"translation_backend": LOCAL_BACKEND, LOCAL_BACKEND: {"parallel": parallel}}
    argv = server_command(settings)
    assert argv[argv.index("--parallel") + 1] == str(parallel)


def test_server_default_parallel_slots():
    argv = server_command({"translation_backend": LOCAL_BACKEND, LOCAL_BACKEND: {}})
    assert argv[argv.index("--parallel") + 1] == "1"


def test_parallel_field_round_trip(qt):
    from livetranslate.ui.settings.translation_local import LocalTranslationSettings

    panel = LocalTranslationSettings({"parallel": 8})
    assert panel._parallel.value() == 8
    assert panel.get_settings()["parallel"] == 8
    panel._parallel.setValue(4)
    saved = panel.get_settings()
    assert saved["parallel"] == 4
    restored = LocalTranslationSettings(saved)
    assert restored._parallel.value() == 4
    panel.close()
    restored.close()


def test_plamo_08b_shares_2b_defaults_in_model_selector(qt):
    from livetranslate.translation.local.catalog import PLAMO_MODEL, PLAMO_08B_MODEL
    from livetranslate.translation.local.config import PLAMO_OPTIONS
    from livetranslate.ui.settings.translation_local import LocalTranslationSettings

    panel = LocalTranslationSettings({"model": PLAMO_MODEL, "parallel": 4})
    assert panel._model_combo.findText(PLAMO_08B_MODEL) >= 0
    assert panel._sampling_options() == PLAMO_OPTIONS
    panel._model_combo.setCurrentText(PLAMO_08B_MODEL)
    assert panel.selected_model() == PLAMO_08B_MODEL
    assert panel._sampling_options() == PLAMO_OPTIONS
    assert panel.get_settings()["parallel"] == 4
    panel._temperature.setValue(0.2)
    panel._model_combo.setCurrentText(PLAMO_MODEL)
    assert panel._temperature.value() == 0.0
    panel._model_combo.setCurrentText(PLAMO_08B_MODEL)
    assert panel._temperature.value() == 0.2
    panel.close()


def test_hymt_sampling_groups_round_trip(qt):
    from livetranslate.translation.local.catalog import HYMT_18B_MODELS, HYMT_7B_MODELS
    from livetranslate.ui.settings.translation_local import LocalTranslationSettings
    from livetranslate.translation.local.config import HY_MT_OPTIONS

    q8_18, q4_18 = HYMT_18B_MODELS
    q8_7, q4_7 = HYMT_7B_MODELS
    panel = LocalTranslationSettings({
        "model": q8_18, "parallel": 4,
        "model_options": {q8_18: {"temperature": 0.2}, q4_18: {"temperature": 0.4}},
    })
    for model in (q8_18, q4_18, q8_7, q4_7):
        assert panel._model_combo.findText(model) >= 0
    assert panel._temperature.value() == 0.2
    panel._model_combo.setCurrentText(q4_18)
    assert panel._temperature.value() == 0.2
    panel._temperature.setValue(0.3)
    panel._model_combo.setCurrentText(q8_18)
    assert panel._temperature.value() == 0.3

    panel._model_combo.setCurrentText(q8_7)
    assert panel._sampling_options() == HY_MT_OPTIONS
    panel._temperature.setValue(0.9)
    panel._model_combo.setCurrentText(q4_7)
    assert panel._temperature.value() == 0.9
    panel._model_combo.setCurrentText(q4_18)
    assert panel._temperature.value() == 0.3

    saved = panel.get_settings()
    assert set(saved["model_options"]) == {"Hy-MT3-1.8B", "Hy-MT3-7B"}
    assert saved["parallel"] == 4
    restored = LocalTranslationSettings(saved)
    assert restored.get_settings() == saved
    restored._model_combo.setCurrentText(q8_7)
    assert restored._temperature.value() == 0.9
    panel.close()
    restored.close()


def test_plamo_8b_independent_sampling_round_trip(qt):
    from livetranslate.translation.local.catalog import PLAMO_MODEL, PLAMO_08B_MODEL, PLAMO_8B_MODEL
    from livetranslate.translation.local.config import PLAMO_OPTIONS
    from livetranslate.ui.settings.translation_local import LocalTranslationSettings

    panel = LocalTranslationSettings({"model": PLAMO_MODEL, "parallel": 4})
    panel._temperature.setValue(0.2)
    panel._model_combo.setCurrentText(PLAMO_08B_MODEL)
    panel._temperature.setValue(0.1)
    assert panel._model_combo.findText(PLAMO_8B_MODEL) >= 0
    panel._model_combo.setCurrentText(PLAMO_8B_MODEL)
    assert panel._sampling_options() == PLAMO_OPTIONS
    panel._temperature.setValue(0.3)
    panel._model_combo.setCurrentText(PLAMO_MODEL)
    assert panel._temperature.value() == 0.2
    panel._model_combo.setCurrentText(PLAMO_08B_MODEL)
    assert panel._temperature.value() == 0.1
    panel._model_combo.setCurrentText(PLAMO_8B_MODEL)
    assert panel._temperature.value() == 0.3
    saved = panel.get_settings()
    assert set(saved["model_options"]) == {PLAMO_MODEL, PLAMO_08B_MODEL, PLAMO_8B_MODEL}
    assert saved["parallel"] == 4
    restored = LocalTranslationSettings(saved)
    assert restored.get_settings() == saved
    panel.close()
    restored.close()


def test_history_control_shared_by_all_local_models(qt):
    from livetranslate.translation.local.catalog import HYMT_18B_MODELS, PLAMO_MODEL
    from livetranslate.ui.settings.translation_local import LocalTranslationSettings
    from livetranslate.i18n import t
    panel = LocalTranslationSettings({"model": PLAMO_MODEL, "context_turns": 5})
    assert panel._context_turns.isEnabled()
    panel._model_combo.setCurrentText(HYMT_18B_MODELS[0])
    assert panel._context_turns.isEnabled()
    assert panel._context_turns.toolTip() == t("context_turns_hint")
    assert panel.get_settings()["context_turns"] == 5
    panel._model_combo.setCurrentText(PLAMO_MODEL)
    assert panel._context_turns.isEnabled()
    assert panel._context_turns.value() == 5
    panel.close()


def test_api_model_context_zero_round_trip(qt):
    from livetranslate.ui.dialogs import ModelEditDialog
    dialog = ModelEditDialog(model_data={"name": "test", "model": "test", "context_turns": 5})
    dialog._context_turns.setValue(0)
    saved = dialog.get_data()
    assert saved["context_turns"] == 0
    restored = ModelEditDialog(model_data=saved)
    assert restored._context_turns.value() == 0
    assert restored.get_data()["context_turns"] == 0
    dialog.close()
    restored.close()


def test_plamo_glossary_path_and_port_round_trip(qt):
    from livetranslate.translation.local.catalog import PLAMO_MODEL, HYMT_18B_MODELS
    from livetranslate.ui.settings.translation_local import LocalTranslationSettings
    panel = LocalTranslationSettings({"model": PLAMO_MODEL, "glossary_path": "terms.txt", "port": 8123})
    assert panel._glossary_edit.isEnabled()
    assert panel._glossary_open_folder.isEnabled()
    assert panel._glossary_update.isEnabled()
    assert panel._glossary_edit.text() == "terms.txt"
    assert panel.get_settings()["glossary_path"] == "terms.txt"
    assert panel.get_settings()["port"] == 8123
    panel._model_combo.setCurrentText(HYMT_18B_MODELS[0])
    assert panel._glossary_edit.isEnabled()
    assert panel._glossary_open_folder.isEnabled()
    assert panel._glossary_update.isEnabled()
    assert panel.get_settings()["glossary_path"] == "terms.txt"
    panel._model_combo.setCurrentText(PLAMO_MODEL)
    assert panel._glossary_edit.isEnabled()
    assert panel._glossary_open_folder.isEnabled()
    assert panel._glossary_update.isEnabled()
    assert panel._glossary_edit.text() == "terms.txt"



def test_plamo_glossary_update_button_emits_current_path(qt):
    from livetranslate.translation.local.catalog import PLAMO_MODEL
    from livetranslate.ui.settings.translation_local import LocalTranslationSettings

    panel = LocalTranslationSettings({"model": PLAMO_MODEL, "glossary_path": "terms.txt"})
    requested = []
    panel.glossary_update_requested.connect(requested.append)
    panel._glossary_update.click()
    panel._glossary_edit.setText("  edited.txt  ")
    panel._glossary_update.click()
    panel._glossary_edit.clear()
    assert not panel._glossary_open_folder.isEnabled()
    panel._glossary_update.click()
    assert requested == ["terms.txt", "edited.txt", ""]
    panel.close()


def test_flusher_section_url_copy_and_model_visibility(qt):
    from PyQt6.QtWidgets import QPushButton
    from livetranslate.translation.local.catalog import PLAMO_MODELS, PLAMO_MODEL, HYMT_18B_MODELS
    from livetranslate.ui.settings.translation_local import LocalTranslationSettings
    from livetranslate.i18n import t

    panel = LocalTranslationSettings({"model": PLAMO_MODEL, "port": 9999})
    try:
        panel.set_flusher_languages("auto", "zh-hant")
        assert panel._flusher_url.isReadOnly()
        assert panel._flusher_url.text() == "http://127.0.0.1:9999/translate?q=$q&sl=auto&tl=zh-hant"
        assert panel._flusher_link.openExternalLinks()
        assert "https://github.com/ys-j/YoutubeLiveChatFlusher" in panel._flusher_link.text()
        panel._port.setValue(8123)
        panel.set_flusher_languages("ja", "en")
        expected = "http://127.0.0.1:8123/translate?q=$q&sl=ja&tl=en"
        assert panel._flusher_url.text() == expected
        copy_button = next(btn for btn in panel._flusher_section.findChildren(QPushButton)
                           if btn.text() == t("local_copy_link"))
        copy_button.click()
        assert qt.clipboard().text() == expected
        panel._model_combo.setCurrentText(HYMT_18B_MODELS[0])
        assert panel._flusher_section.isHidden()
        for model in PLAMO_MODELS:
            panel._model_combo.setCurrentText(model)
            assert not panel._flusher_section.isHidden()
            assert panel._flusher_url.text() == expected
        assert "flusher_url" not in panel.get_settings()
    finally:
        panel.close()


def test_host_field_removed_for_all_local_models(qt):
    from livetranslate.translation.local.catalog import MODEL_ASSETS
    from livetranslate.ui.settings.translation_local import LocalTranslationSettings
    panel = LocalTranslationSettings({"host": "0.0.0.0"})
    try:
        for model in MODEL_ASSETS:
            panel._model_combo.setCurrentText(model)
            assert not hasattr(panel, "_host")
            assert "host" not in panel.get_settings()
    finally:
        panel.close()
