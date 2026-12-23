"""Local CrispASR settings UI; release version check via crispasr.exe."""
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QCheckBox, QComboBox, QFormLayout, QGroupBox, QVBoxLayout, QWidget

from livetranslate.asr.local_settings import (
    ASR_DEFAULT, ASR_MODELS, CRISPASR_EXECUTABLE, CRISPASR_RELEASE_URL, CRISPASR_PACKAGES,
    VAD_DEFAULT, VAD_MODELS, MAX_SPEECH_MIN_S, MAX_SPEECH_MAX_S, PERIODIC_ASR_KEY,
    PERIODIC_MAX_SPEECH_MIN_S, parse_crispasr_version, periodic_asr_parameters,
    periodic_interval_max_ms, shared_asr_parameters, version_status,
)
from livetranslate.config.defaults import PERIODIC_INTERVAL_STEP_MS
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
    periodic_asr_changed = pyqtSignal(bool)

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
        self._periodic_asr = QCheckBox(t("crispasr_periodic_asr"))
        self._periodic_asr.setChecked(settings.get(PERIODIC_ASR_KEY) is True)
        layout.addWidget(self._periodic_asr)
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
        self._mode_parameters = {
            False: {key: parameters[key] for key in ("max_speech", "vad_min_silence_duration_ms")},
            True: periodic_asr_parameters(settings),
        }
        self._periodic_enabled = self._periodic_asr.isChecked()
        parameters.update(self._mode_parameters[self._periodic_enabled])
        self._periodic_interval_row = QWidget()
        interval_form = QFormLayout(self._periodic_interval_row)
        interval_form.setContentsMargins(0, 0, 0, 0)
        self._periodic_interval_ms = self._int_field(
            interval_form, t("crispasr_periodic_interval"),
            PERIODIC_INTERVAL_STEP_MS, periodic_interval_max_ms(
                max(PERIODIC_MAX_SPEECH_MIN_S, self._mode_parameters[True]["max_speech"])),
            self._mode_parameters[True]["periodic_interval_ms"], step=PERIODIC_INTERVAL_STEP_MS)
        self._periodic_interval_ms.setKeyboardTracking(False)
        self._align_periodic_interval(self._periodic_interval_ms.value())
        self._periodic_interval_ms.valueChanged.connect(self._align_periodic_interval)
        self._periodic_interval_ms.setSuffix(" ms")
        layout.addWidget(self._periodic_interval_row)
        self._periodic_interval_row.setVisible(self._periodic_enabled)
        max_speech_form = QFormLayout()
        self._max_speech = self._float_field(
            PERIODIC_MAX_SPEECH_MIN_S if self._periodic_enabled else MAX_SPEECH_MIN_S, MAX_SPEECH_MAX_S)
        self._max_speech.setSingleStep(0.5)
        self._max_speech.setSuffix(" s")
        self._max_speech.setValue(parameters["max_speech"])
        self._max_speech.valueChanged.connect(self._update_interval_limit)
        self._update_interval_limit(self._max_speech.value())
        max_speech_form.addRow(t("crispasr_max_speech"), self._max_speech)
        layout.addLayout(max_speech_form)
        self._shared_parameters_group = QGroupBox(t("crispasr_shared_parameters"))
        form = QFormLayout(self._shared_parameters_group)
        self._vad_threshold = self._float_field(0.0, 1.0)
        self._vad_threshold.setValue(parameters["vad_threshold"])
        form.addRow("--vad-threshold", self._vad_threshold)
        self._vad_min_silence_duration_ms = self._int_field(
            form, "--vad-min-silence-duration-ms", 0, 2**31 - 1,
            parameters["vad_min_silence_duration_ms"], step=64)
        self._vad_min_speech_duration_ms = self._int_field(
            form, "--vad-min-speech-duration-ms", 0, 2**31 - 1,
            parameters["vad_min_speech_duration_ms"], step=32)
        self._neg_threshold = self._float_field(0.0, 1.0)
        self._neg_threshold.setValue(parameters["neg_threshold"])
        form.addRow("--neg_threshold", self._neg_threshold)
        layout.addWidget(self._shared_parameters_group)
        self._periodic_asr.toggled.connect(self._switch_periodic_asr)

    def _align_periodic_interval(self, value):
        # QSpinBox step constrains arrows, but typed values also need alignment.
        step = PERIODIC_INTERVAL_STEP_MS
        if value % step:
            self._periodic_interval_ms.setValue(value // step * step)

    def _update_interval_limit(self, max_speech):
        if self._periodic_enabled:
            self._periodic_interval_ms.setMaximum(periodic_interval_max_ms(max_speech))

    def _save_mode_parameters(self):
        self._mode_parameters[self._periodic_enabled].update({
            "max_speech": self._max_speech.value(),
            "vad_min_silence_duration_ms": self._vad_min_silence_duration_ms.value(),
        })
        self._mode_parameters[True]["periodic_interval_ms"] = self._periodic_interval_ms.value()

    def _switch_periodic_asr(self, enabled):
        self._save_mode_parameters()
        self._periodic_enabled = enabled
        parameters = self._mode_parameters[enabled]
        # Do not clamp the preserved interval using the other mode's Max speech.
        self._max_speech.blockSignals(True)
        self._max_speech.setMinimum(PERIODIC_MAX_SPEECH_MIN_S if enabled else MAX_SPEECH_MIN_S)
        self._max_speech.setValue(parameters["max_speech"])
        self._max_speech.blockSignals(False)
        self._update_interval_limit(self._max_speech.value())
        self._vad_min_silence_duration_ms.setValue(parameters["vad_min_silence_duration_ms"])
        self._periodic_interval_row.setVisible(enabled)
        self.periodic_asr_changed.emit(enabled)

    def periodic_asr_enabled(self):
        return self._periodic_enabled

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
        self._save_mode_parameters()
        return {
            "crispasr_path": self._custom_path(self._runtime_edit),
            "asr_model": self.selected_asr_model(),
            "model_path": self._custom_path(self._model_edit),
            "vad_model": self._vad_combo.currentText(),
            "vad_model_path": self._custom_path(self._vad_edit),
            PERIODIC_ASR_KEY: self._periodic_enabled,
            **self._mode_parameters[False],
            "periodic_asr_parameters": dict(self._mode_parameters[True]),
            "vad_threshold": self._vad_threshold.value(),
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
