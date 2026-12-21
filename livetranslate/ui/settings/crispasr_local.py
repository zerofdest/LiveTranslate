"""Local CrispASR settings UI; release version check via crispasr.exe."""
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QComboBox, QFormLayout, QGroupBox, QVBoxLayout, QWidget

from livetranslate.asr.local_settings import (
    ASR_DEFAULT, ASR_MODELS, CRISPASR_EXECUTABLE, CRISPASR_RELEASE_URL, CRISPASR_PACKAGES,
    VAD_DEFAULT, VAD_MODELS, MAX_SPEECH_MIN_S, MAX_SPEECH_MAX_S, parse_crispasr_version, shared_asr_parameters, version_status,
)
from livetranslate.i18n import t
from livetranslate.paths import CRISPASR_DIR, MODEL_DIR
from livetranslate.ui.message_box import SilentMessageBox
from livetranslate.ui.settings.local_controls import LocalSettingsHelpers
from livetranslate.ui.settings.runtime_validation import (
    DownloadTarget, RuntimeConfirmation, RuntimeStatus,
)


class CrispASRLocalSettings(RuntimeConfirmation, LocalSettingsHelpers, QWidget):
    confirmation_checked = pyqtSignal(bool)
    confirmation_problem = pyqtSignal(object)
    asr_model_changed = pyqtSignal(str)

    def __init__(self, settings):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self._runtime_edit, self._runtime_light = self._add_path(
            layout, "crispasr_path", settings.get("crispasr_path") or str(CRISPASR_DIR),
            CRISPASR_DIR, "local_download_update", self._choose_runtime,
        )
        self._setup_runtime_validation(
            required_files=((CRISPASR_EXECUTABLE, "crispasr_missing"),),
            catalog=(CRISPASR_PACKAGES, CRISPASR_RELEASE_URL, "crispasr_release_page"),
            checking_key="crispasr_checking_version",
            interpret_version=self._interpret_version,
        )

        self._asr_combo = self._add_model_combo(
            layout, "crispasr_asr_model", ASR_MODELS, settings.get("asr_model"), ASR_DEFAULT)
        self._asr_combo.currentTextChanged.connect(self.asr_model_changed.emit)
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
        # Startup model existence checks belong to the inference worker.
        # A hidden panel probes its selected models only when shown/confirmed.
        for light in (self._model_light, self._vad_light):
            self._set_light(light, "gray", t("local_check_on_focus_out"))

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
        self._vad_min_speech_duration_ms = self._int_field(
            form, "--vad-min-speech-duration-ms", 0, 2**31 - 1,
            parameters["vad_min_speech_duration_ms"], step=50)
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

    def selected_asr_model(self):
        return self._asr_combo.currentText()

    def get_settings(self):
        return {
            "crispasr_path": self._custom_path(self._runtime_edit),
            "asr_model": self.selected_asr_model(),
            "model_path": self._custom_path(self._model_edit),
            "vad_model": self._vad_combo.currentText(),
            "vad_model_path": self._custom_path(self._vad_edit),
            "max_speech": self._max_speech.value(),
            "vad_threshold": self._vad_threshold.value(),
            "vad_min_silence_duration_ms": self._vad_min_silence_duration_ms.value(),
            "vad_min_speech_duration_ms": self._vad_min_speech_duration_ms.value(),
            "neg_threshold": self._neg_threshold.value(),
        }

    def showEvent(self, event):
        super().showEvent(event)
        self._check_runtime()
        self._check_models()

    def hideEvent(self, event):
        self.cancel_confirmation()
        super().hideEvent(event)

    @staticmethod
    def _interpret_version(output):
        version = parse_crispasr_version(output) if output is not None else None
        key = version_status(version)
        ready = key == "crispasr_version_ok"
        message = t(key).format(version=".".join(map(str, version)) if version else "")
        return RuntimeStatus(ready, "green" if ready else "red", message)

    def _missing_model_targets(self):
        asr_ready, vad_ready = self._check_models()
        return tuple(target for ready, target in (
            (asr_ready, DownloadTarget("asr", "local_download", self._model_light, self._download_asr)),
            (vad_ready, DownloadTarget("vad", "local_download", self._vad_light, self._download_vad)),
        ) if not ready)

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
        if self._confirmation_active:
            return
        if self._neg_threshold.value() > self._vad_threshold.value():
            self.confirmation_problem.emit(self._vad_light)
            SilentMessageBox.warning(self, t("error_title"), t("crispasr_invalid_thresholds"))
            self.confirmation_checked.emit(False)
            return
        super().check_for_confirmation()

    def _download_asr(self):
        self._show_download(ASR_MODELS[self._asr_combo.currentText()], self._model_edit)
        self._check_models()

    def _download_vad(self):
        self._show_download(VAD_MODELS[self._vad_combo.currentText()], self._vad_edit)
        self._check_models()
