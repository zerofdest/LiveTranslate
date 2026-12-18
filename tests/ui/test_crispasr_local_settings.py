"""CrispASR settings-only UI regression tests."""
import os
from pathlib import Path
from unittest.mock import Mock, patch

import pytest
from livetranslate.asr.local_settings import (
    ASR_DEFAULT, ASR_MODELS, CRISPASR_PACKAGES, DEFAULTS, VAD_DEFAULT, VAD_MODELS,
    parse_crispasr_version, version_status,
)
from livetranslate.paths import CRISPASR_DIR, MODEL_DIR


@pytest.mark.parametrize("value, expected", [
    ("0.8.59", "crispasr_version_old"),
    ("0.8.60", "crispasr_version_ok"),
    ("0.8.61", "crispasr_version_unsupported"),
    ("0.8.6", "crispasr_version_old"),
    ("invalid", "crispasr_version_failed"),
])
def test_version_parser(value, expected):
    output = f"=== build info ===\r\n version       : {value}\r\n git date : 2026-12-15T03:08:39+01:00"
    assert version_status(parse_crispasr_version(output)) == expected


@pytest.fixture(scope="module")
def qt():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    pytest.importorskip("PyQt6")
    from PyQt6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    app.setQuitOnLastWindowClosed(False)
    return app


def test_defaults_and_model_selection(qt, tmp_path):
    from livetranslate.ui.settings.crispasr_local import CrispASRLocalSettings
    w = CrispASRLocalSettings({})
    assert w._runtime_edit.text() == str(CRISPASR_DIR)
    assert w._model_edit.text() == w._vad_edit.text() == str(MODEL_DIR)
    assert w.get_settings() == {
        "crispasr_path": "", "asr_model": ASR_DEFAULT, "model_path": "",
        "vad_model": VAD_DEFAULT, "vad_model_path": "", **DEFAULTS,
    }
    w._model_edit.setText(str(tmp_path))
    w._vad_edit.setText(str(tmp_path))
    (tmp_path / ASR_MODELS[ASR_DEFAULT].filename).touch()
    (tmp_path / VAD_MODELS[VAD_DEFAULT].filename).touch()
    assert w._check_models() == (True, True)
    assert "#2c9d52" in w._model_light.styleSheet()
    w._asr_combo.setCurrentText("cohere-transcribe-2")
    assert "#d63a43" in w._model_light.styleSheet()
    w._vad_threshold.setValue(0.72)
    w._neg_threshold.setValue(0.4)
    w._vad_min_silence_duration_ms.setValue(750)
    saved = w.get_settings()
    restored = CrispASRLocalSettings(saved)
    assert restored.get_settings() == saved
    w.close()
    restored.close()


@pytest.mark.skipif(os.name == "nt", reason="Uses a POSIX executable as a version-probe fixture")
@pytest.mark.parametrize("version, expected, color", [
    ("0.8.59", False, "#d63a43"),
    ("0.8.60", True, "#2c9d52"),
    ("0.8.61", False, "#d63a43"),
    (None, False, "#d63a43"),
])
def test_confirmation_probes_even_if_not_visible(qt, tmp_path, version, expected, color):
    from PyQt6.QtTest import QTest
    from livetranslate.ui.settings.crispasr_local import CrispASRLocalSettings
    from livetranslate.i18n import t
    if version is not None:
        exe = tmp_path / "crispasr.exe"
        exe.write_text(f"#!/bin/sh\nprintf '=== build info ===\\n version : {version}\\n'\n")
        exe.chmod(0o755)
    (tmp_path / ASR_MODELS[ASR_DEFAULT].filename).touch()
    (tmp_path / VAD_MODELS[VAD_DEFAULT].filename).touch()
    w = CrispASRLocalSettings({
        "crispasr_path": str(tmp_path), "model_path": str(tmp_path), "vad_model_path": str(tmp_path),
    })
    signal = Mock()
    w.confirmation_checked.connect(signal)
    with (patch("livetranslate.ui.settings.crispasr_local.SilentMessageBox.warning") as warning,
          patch.object(w, "_choose_runtime") as download):
        w.check_for_confirmation()
        for _ in range(100):
            if signal.called:
                break
            QTest.qWait(20)
        signal.assert_called_once_with(expected)
        assert color in w._runtime_light.styleSheet()
        if expected:
            warning.assert_not_called()
            download.assert_not_called()
        else:
            download.assert_called_once_with()
            key = "crispasr_missing" if version is None else version_status(parse_crispasr_version(f"version: {version}"))
            assert warning.call_args.args[2] == t(key).format(version=version)
    w.cancel_confirmation()
    w.close()


def test_confirmation_missing_models(qt, tmp_path):
    from livetranslate.ui.settings.crispasr_local import CrispASRLocalSettings
    w = CrispASRLocalSettings({"model_path": str(tmp_path), "vad_model_path": str(tmp_path)})
    signal = Mock()
    w.confirmation_checked.connect(signal)
    with (patch("livetranslate.ui.settings.crispasr_local.SilentMessageBox.warning") as warning,
          patch.object(w, "_check_runtime", side_effect=lambda **kw:
                       w._runtime_result("crispasr_version_ok", (0, 8, 60))),
          patch.object(w, "_download_asr") as asr,
          patch.object(w, "_download_vad") as vad):
        w.check_for_confirmation()
        signal.assert_called_once_with(False)
        asr.assert_called_once_with()
        vad.assert_not_called()
        assert ASR_MODELS[ASR_DEFAULT].filename in warning.call_args.args[2]
        signal.reset_mock()
        (tmp_path / ASR_MODELS[ASR_DEFAULT].filename).touch()
        w.check_for_confirmation()
        signal.assert_called_once_with(False)
        vad.assert_called_once_with()
        assert VAD_MODELS[VAD_DEFAULT].filename in warning.call_args.args[2]
    w.close()


def test_download_buttons_use_selected_model_and_path(qt, tmp_path):
    from livetranslate.ui.settings.crispasr_local import CrispASRLocalSettings
    w = CrispASRLocalSettings({"model_path": str(tmp_path), "vad_model_path": str(tmp_path)})
    with patch.object(w, "_show_download") as download:
        w._download_asr()
        download.assert_called_with(ASR_MODELS[ASR_DEFAULT], w._model_edit)
        w._asr_combo.setCurrentText("cohere-transcribe-2")
        w._download_asr()
        download.assert_called_with(ASR_MODELS["cohere-transcribe-2"], w._model_edit)
        w._asr_combo.setCurrentText("haas-ja-v1.0")
        w._download_asr()
        download.assert_called_with(ASR_MODELS["haas-ja-v1.0"], w._model_edit)
        w._download_vad()
        download.assert_called_with(VAD_MODELS[VAD_DEFAULT], w._vad_edit)
    w.close()


def test_runtime_catalog_and_haas():
    import re
    assert ASR_MODELS["haas-ja-v1.0"].url == (
        "https://huggingface.co/cstr/Haas-ja-v1.0-GGUF/resolve/main/haas-ja-v1.0-q8_0.gguf?download=true"
    )
    assert len(CRISPASR_PACKAGES) == 9
    assert len({asset.filename for asset in CRISPASR_PACKAGES}) == 9
    assert all(re.fullmatch(r"[0-9a-f]{64}", asset.sha256) for asset in CRISPASR_PACKAGES)
    assert all(asset.url.endswith("/v0.8.60/" + asset.filename) for asset in CRISPASR_PACKAGES)
    assert sum(asset.runtime_executable == "crispasr.exe" for asset in CRISPASR_PACKAGES) == 9
    assert all(asset.filename.endswith(".zip") for asset in CRISPASR_PACKAGES)


@pytest.mark.skipif(os.name == "nt", reason="Uses a POSIX executable fixture")
def test_confirmation_downloads_each_missing_target_then_commits(qt, tmp_path):
    from PyQt6.QtTest import QTest
    from livetranslate.ui.settings.crispasr_local import CrispASRLocalSettings
    w = CrispASRLocalSettings({
        "crispasr_path": str(tmp_path), "model_path": str(tmp_path), "vad_model_path": str(tmp_path),
        "asr_model": "haas-ja-v1.0",
    })
    signal = Mock()
    w.confirmation_checked.connect(signal)
    calls = []

    def install_runtime():
        calls.append("runtime")
        exe = tmp_path / "crispasr.exe"
        exe.write_text("#!/bin/sh\nprintf 'version : 0.8.60\\n'\n")
        exe.chmod(0o755)

    def install_asr():
        calls.append("asr")
        (tmp_path / ASR_MODELS["haas-ja-v1.0"].filename).touch()

    def install_vad():
        calls.append("vad")
        (tmp_path / VAD_MODELS[VAD_DEFAULT].filename).touch()

    with (patch("livetranslate.ui.settings.crispasr_local.SilentMessageBox.warning"),
          patch.object(w, "_choose_runtime", side_effect=install_runtime),
          patch.object(w, "_download_asr", side_effect=install_asr),
          patch.object(w, "_download_vad", side_effect=install_vad)):
        w.check_for_confirmation()
        for _ in range(100):
            if signal.called:
                break
            QTest.qWait(20)
        signal.assert_called_once_with(True)
        assert calls == ["runtime", "asr", "vad"]
        for light in (w._runtime_light, w._model_light, w._vad_light):
            assert "#2c9d52" in light.styleSheet()
    w.close()


def test_cancel_confirmation_during_warning_does_not_open_download(qt, tmp_path):
    from livetranslate.ui.settings.crispasr_local import CrispASRLocalSettings
    w = CrispASRLocalSettings({"crispasr_path": str(tmp_path)})
    with (patch("livetranslate.ui.settings.crispasr_local.SilentMessageBox.warning",
                side_effect=lambda *args: w.cancel_confirmation()),
          patch.object(w, "_choose_runtime") as download):
        w.check_for_confirmation()
        download.assert_not_called()
        assert w._confirmation_downloads is None
    w.close()


def test_runtime_chooser_routes_selected_asset(qt, tmp_path):
    from livetranslate.ui.settings.crispasr_local import CrispASRLocalSettings
    w = CrispASRLocalSettings({"crispasr_path": str(tmp_path)})
    with (patch.object(w, "_choose_runtime_asset", return_value=CRISPASR_PACKAGES[-1]) as chooser,
          patch.object(w, "_show_download") as download):
        w._choose_runtime()
        assert chooser.call_args.args[0] == CRISPASR_PACKAGES
        download.assert_called_once_with(CRISPASR_PACKAGES[-1], w._runtime_edit)
    w.close()


def test_asr_parameters_shared_across_all_models(qt):
    import json
    from livetranslate.ui.settings.crispasr_local import CrispASRLocalSettings

    w = CrispASRLocalSettings({})
    try:
        for model in ASR_MODELS:
            w._asr_combo.setCurrentText(model)
            assert {key: w.get_settings()[key] for key in DEFAULTS} == DEFAULTS

        custom = {
            "vad_threshold": 0.72, "vad_min_silence_duration_ms": 750,
            "neg_threshold": 0.4, "max_speech": 6.5,
        }
        for key, value in custom.items():
            getattr(w, f"_{key}").setValue(value)

        for model in ASR_MODELS:
            w._asr_combo.setCurrentText(model)
            saved = json.loads(json.dumps(w.get_settings()))
            assert saved["asr_model"] == model
            assert {key: saved[key] for key in DEFAULTS} == custom
            restored = CrispASRLocalSettings(saved)
            try:
                for other_model in ASR_MODELS:
                    restored._asr_combo.setCurrentText(other_model)
                    assert {key: restored.get_settings()[key] for key in DEFAULTS} == custom
            finally:
                restored.close()
    finally:
        w.close()
