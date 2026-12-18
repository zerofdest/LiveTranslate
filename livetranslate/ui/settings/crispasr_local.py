"""Local CrispASR settings UI; release version check via crispasr.exe."""
from PyQt6.QtCore import QProcess, QTimer, pyqtSignal
from PyQt6.QtWidgets import QComboBox, QFormLayout, QGroupBox, QVBoxLayout, QWidget

from livetranslate.asr.local_settings import (
    ASR_DEFAULT, ASR_MODELS, CRISPASR_EXECUTABLE, CRISPASR_RELEASE_URL, CRISPASR_PACKAGES,
    VAD_DEFAULT, VAD_MODELS, MAX_SPEECH_MIN_S, MAX_SPEECH_MAX_S, parse_crispasr_version, shared_asr_parameters, version_status,
)
from livetranslate.i18n import t
from livetranslate.paths import CRISPASR_DIR, MODEL_DIR
from livetranslate.ui.message_box import SilentMessageBox
from livetranslate.ui.settings.translation_local import LocalSettingsHelpers


class CrispASRLocalSettings(LocalSettingsHelpers, QWidget):
    confirmation_checked = pyqtSignal(bool)

    def __init__(self, settings):
        super().__init__()
        self._probe_process = None
        self._confirmation_downloads = None
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self._runtime_edit, self._runtime_light = self._add_path(
            layout, "crispasr_path", settings.get("crispasr_path") or str(CRISPASR_DIR),
            CRISPASR_DIR, "local_download_update", self._choose_runtime,
        )
        self._runtime_edit.textChanged.connect(self._invalidate_version)
        self._runtime_edit.editingFinished.connect(self._check_runtime)
        self._set_light(self._runtime_light, "red", t("crispasr_missing"))

        self._asr_combo = self._add_model_combo(
            layout, "crispasr_asr_model", ASR_MODELS, settings.get("asr_model"), ASR_DEFAULT)
        self._model_edit, self._model_light = self._add_path(
            layout, "local_model_path", settings.get("model_path") or str(MODEL_DIR),
            MODEL_DIR, "local_download", self._download_asr,
        )
        self._vad_combo = self._add_model_combo(
            layout, "crispasr_vad_model", VAD_MODELS, settings.get("vad_model"), VAD_DEFAULT)
        self._vad_edit, self._vad_light = self._add_path(
            layout, "crispasr_vad_model_path", settings.get("vad_model_path") or str(MODEL_DIR),
            MODEL_DIR, "local_download", self._download_vad,
        )
        for combo, field in ((self._asr_combo, self._model_edit),
                             (self._vad_combo, self._vad_edit)):
            combo.currentIndexChanged.connect(self._check_models)
            field.textChanged.connect(self._check_models)
        self._check_models()

        # One set of widgets for all models; switching models only checks assets.
        parameters = shared_asr_parameters(settings)
        max_speech_form = QFormLayout()
        self._max_speech = self._float_field(MAX_SPEECH_MIN_S, MAX_SPEECH_MAX_S)
        self._max_speech.setSingleStep(0.5)
        self._max_speech.setSuffix(" s")
        self._max_speech.setValue(parameters["max_speech"])
        max_speech_form.addRow(t("crispasr_max_speech"), self._max_speech)
        layout.addLayout(max_speech_form)
        self._shared_parameters_group = QGroupBox(t("crispasr_shared_parameters"))
        form = QFormLayout(self._shared_parameters_group)
        self._vad_threshold = self._float_field(0.0, 1.0)
        self._vad_threshold.setValue(parameters["vad_threshold"])
        form.addRow("--vad-threshold", self._vad_threshold)
        self._vad_min_silence_duration_ms = self._int_field(
            form, "--vad-min-silence-duration-ms", 0, 2**31 - 1,
            parameters["vad_min_silence_duration_ms"], step=50)
        self._neg_threshold = self._float_field(0.0, 1.0)
        self._neg_threshold.setValue(parameters["neg_threshold"])
        form.addRow("--neg_threshold", self._neg_threshold)
        layout.addWidget(self._shared_parameters_group)

    @staticmethod
    def _add_model_combo(layout, label, assets, selected, default):
        form = QFormLayout()
        combo = QComboBox()
        combo.addItems(list(assets))
        combo.setCurrentText(selected if selected in assets else default)
        form.addRow(t(label), combo)
        layout.addLayout(form)
        return combo

    def get_settings(self):
        return {
            "crispasr_path": self._custom_path(self._runtime_edit),
            "asr_model": self._asr_combo.currentText(),
            "model_path": self._custom_path(self._model_edit),
            "vad_model": self._vad_combo.currentText(),
            "vad_model_path": self._custom_path(self._vad_edit),
            "max_speech": self._max_speech.value(),
            "vad_threshold": self._vad_threshold.value(),
            "vad_min_silence_duration_ms": self._vad_min_silence_duration_ms.value(),
            "neg_threshold": self._neg_threshold.value(),
        }

    def showEvent(self, event):
        super().showEvent(event)
        if self._confirmation_downloads is None:
            self._check_runtime()
            self._check_models()

    def _invalidate_version(self):
        self._discard_probe()
        self._set_light(self._runtime_light, "gray", t("local_check_on_focus_out"))

    def _check_runtime(self, *, confirming=False):
        if self._confirmation_downloads is not None and not confirming:
            return
        self._discard_probe()
        if not self.isVisible() and not confirming:
            return
        try:
            executable = self._directory(self._runtime_edit) / CRISPASR_EXECUTABLE
            exists = executable.is_file()
        except (OSError, RuntimeError, ValueError):
            exists = False
        if not exists:
            self._runtime_result("crispasr_missing")
            return
        self._set_light(self._runtime_light, "gray", t("crispasr_checking_version"))
        process = QProcess(self)
        self._probe_process = process
        process.setWorkingDirectory(str(executable.parent))
        process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        process.finished.connect(lambda code, status: self._read_version(
            process, code == 0 and status == QProcess.ExitStatus.NormalExit))
        process.errorOccurred.connect(lambda _: self._read_version(process, False))
        timer = QTimer(process)
        timer.setSingleShot(True)
        timer.timeout.connect(process.kill)
        timer.start(5000)
        process.start(str(executable), ["--version"])

    def _read_version(self, process, success):
        if process is not self._probe_process:
            return
        version = parse_crispasr_version(
            bytes(process.readAllStandardOutput()).decode("utf-8", "replace")) if success else None
        self._discard_probe()
        self._runtime_result(version_status(version), version)

    def _runtime_result(self, key, version=None):
        ready = key == "crispasr_version_ok"
        message = t(key).format(version=".".join(map(str, version)) if version else "")
        self._set_light(self._runtime_light, "green" if ready else "red", message)
        self._continue_confirmation(ready)

    def _continue_confirmation(self, runtime_ready):
        downloads = self._confirmation_downloads
        if downloads is None:
            return
        asr_ready, vad_ready = self._check_models()
        if not runtime_ready:
            target, title, light, download = (
                "runtime", "local_download_update", self._runtime_light, self._choose_runtime)
        elif not asr_ready:
            target, title, light, download = (
                "asr", "local_download", self._model_light, self._download_asr)
        elif not vad_ready:
            target, title, light, download = (
                "vad", "local_download", self._vad_light, self._download_vad)
        else:
            self._complete_confirmation(True)
            return

        # Each invalid target gets one download prompt per Confirm. A canceled
        # or failed download must not recursively reopen the same dialog.
        if target in downloads:
            self._complete_confirmation(False)
            return
        downloads.add(target)
        SilentMessageBox.warning(self, t(title), light.toolTip())
        if self._confirmation_downloads is downloads:
            download()
        if self._confirmation_downloads is downloads:
            self._check_runtime(confirming=True)

    def _complete_confirmation(self, ready):
        if self._confirmation_downloads is not None:
            self._confirmation_downloads = None
            self.confirmation_checked.emit(ready)

    def _check_models(self):
        results = []
        for combo, field, light, assets in (
            (self._asr_combo, self._model_edit, self._model_light, ASR_MODELS),
            (self._vad_combo, self._vad_edit, self._vad_light, VAD_MODELS),
        ):
            filename = assets[combo.currentText()].filename
            try:
                exists = (self._directory(field) / filename).is_file()
            except (OSError, RuntimeError, ValueError):
                exists = False
            key = "local_model_found" if exists else "local_model_missing"
            self._set_light(light, "green" if exists else "red", t(key).format(filename=filename))
            results.append(exists)
        return tuple(results)

    def check_for_confirmation(self):
        if self._confirmation_downloads is None:
            if self._neg_threshold.value() > self._vad_threshold.value():
                SilentMessageBox.warning(self, t("error_title"), t("crispasr_invalid_thresholds"))
                self.confirmation_checked.emit(False)
                return
            self._confirmation_downloads = set()
            self._check_models()
            self._check_runtime(confirming=True)

    def cancel_confirmation(self):
        self._confirmation_downloads = None
        self._discard_probe()

    def _choose_runtime(self):
        asset = self._choose_runtime_asset(CRISPASR_PACKAGES, CRISPASR_RELEASE_URL,
                                           "crispasr_release_page")
        if asset is not None:
            self._show_download(asset, self._runtime_edit)
            self._check_runtime()

    def _download_asr(self):
        self._show_download(ASR_MODELS[self._asr_combo.currentText()], self._model_edit)
        self._check_models()

    def _download_vad(self):
        self._show_download(VAD_MODELS[self._vad_combo.currentText()], self._vad_edit)
        self._check_models()
