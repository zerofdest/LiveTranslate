"""Settings and downloads for local llama.cpp translation."""

from livetranslate.config.defaults import LOCAL_TRANSLATION_DEFAULTS, DEFAULT_SOURCE_LANGUAGE

import re

from PyQt6.QtCore import QSignalBlocker, Qt, QUrl, pyqtSignal
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFormLayout,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from livetranslate.ui.message_box import SilentMessageBox
from livetranslate.i18n import t, DEFAULT_TARGET_LANGUAGE
from livetranslate.translation.plamo.client import flusher_url
from livetranslate.translation.glossary import glossary_path
from livetranslate.translation.local.config import (
    DEFAULT_LLAMA_DIR, DEFAULT_MODEL_DIR, HY_MT_OPTIONS,
    LLAMA_SERVER_EXECUTABLE, SERVER_DEFAULTS,
    sampling_key, sampling_options, selected_model,
)
from livetranslate.translation.local.catalog import LLAMA_EXECUTABLE, LLAMA_PACKAGES, LLAMA_RELEASE_URL, MIN_LLAMA_BUILD, MODEL_ASSETS, PLAMO_MODELS
from livetranslate.ui.settings.local_controls import LocalSettingsHelpers
from livetranslate.ui.settings.runtime_validation import (
    DownloadTarget, RuntimeConfirmation, RuntimeStatus,
)


def _build_number(output):
    match = re.search(r"\bbuild\s+b?(\d+)\b", output, re.IGNORECASE)
    if match is None:
        match = re.search(r"(?m)^\s*version:\s*(\d+)\s*\(", output)
    return int(match.group(1)) if match else None


class LocalTranslationSettings(RuntimeConfirmation, LocalSettingsHelpers, QGroupBox):
    confirmation_checked = pyqtSignal(bool)
    confirmation_problem = pyqtSignal(object)
    model_changed = pyqtSignal()
    glossary_update_requested = pyqtSignal(str)

    def __init__(self, settings):
        super().__init__(t("group_llama_local"))
        self._flusher_source_lang = DEFAULT_SOURCE_LANGUAGE
        self._flusher_target_lang = DEFAULT_TARGET_LANGUAGE
        sampling_keys = {sampling_key(model) for model in MODEL_ASSETS}
        self._model_options = {
            key: dict(value) for key, value in (settings.get("model_options") or {}).items()
            if key in sampling_keys and isinstance(value, dict)
        }
        self._model = selected_model(settings)
        layout = QVBoxLayout(self)

        self._runtime_edit, self._runtime_light = self._add_path(
            layout, "local_llama_path", settings.get("llama_path") or str(DEFAULT_LLAMA_DIR),
            DEFAULT_LLAMA_DIR, "local_download_update", self._choose_runtime,
        )
        self._setup_runtime_validation(
            required_files=((LLAMA_EXECUTABLE, "local_llama_missing"),
                            (LLAMA_SERVER_EXECUTABLE, "local_llama_server_missing")),
            catalog=(LLAMA_PACKAGES, LLAMA_RELEASE_URL, "local_release_page"),
            checking_key="local_checking_version",
            interpret_version=self._interpret_build,
        )

        self._glossary_edit = QLineEdit(settings.get("glossary_path") or LOCAL_TRANSLATION_DEFAULTS["glossary_path"])
        self._glossary_edit.setPlaceholderText("Optional UTF-8 glossary file")
        self._glossary_browse = QPushButton("Browse...")
        self._glossary_browse.clicked.connect(self._choose_glossary)
        self._glossary_open_folder = QPushButton(t("local_open_folder"))
        self._glossary_open_folder.setToolTip("Open the folder containing the selected glossary file.")
        self._glossary_open_folder.clicked.connect(self._open_glossary_folder)
        self._glossary_update = QPushButton("Update")
        self._glossary_update.setToolTip("Validate and regenerate the shared glossary index when Settings is confirmed.")
        self._glossary_update.clicked.connect(self._request_glossary_update)
        self._glossary_open = QPushButton(t("glossary_open"))
        self._glossary_open.setToolTip(t("glossary_open_hint"))
        self._glossary_open.clicked.connect(self._open_glossary)
        self._glossary_edit.textChanged.connect(self._update_glossary_buttons)
        glossary_controls = QVBoxLayout()
        glossary_controls.addWidget(self._glossary_edit)
        glossary_row = QHBoxLayout()
        glossary_row.addStretch(1)
        glossary_row.addWidget(self._glossary_browse)
        glossary_row.addWidget(self._glossary_open_folder)
        glossary_row.addWidget(self._glossary_update)
        glossary_row.addWidget(self._glossary_open)
        glossary_controls.addLayout(glossary_row)
        self._glossary_section = QWidget()
        glossary_form = QFormLayout(self._glossary_section)
        glossary_form.setContentsMargins(0, 0, 0, 0)
        glossary_form.addRow(t("glossary_path_label"), glossary_controls)
        layout.addWidget(self._glossary_section)

        form = QFormLayout()
        self._context_turns = self._int_field(
            form, t("label_context_turns"), 0, 20, settings.get("context_turns", LOCAL_TRANSLATION_DEFAULTS["context_turns"]),
        )
        self._model_combo = QComboBox()
        for name in MODEL_ASSETS:
            self._model_combo.addItem(name)
        self._model_combo.setCurrentText(self._model)
        form.addRow(t("local_model"), self._model_combo)
        layout.addLayout(form)

        self._model_edit, self._model_light = self._add_path(
            layout, "local_model_path", settings.get("model_path") or str(DEFAULT_MODEL_DIR),
            DEFAULT_MODEL_DIR, "local_download", self._download_model,
        )
        self._set_light(self._model_light, "gray", t("local_check_on_focus_out"))
        self._model_edit.textChanged.connect(self._check_model)

        basic = QFormLayout()
        self._ctx_size = self._int_field(basic, "--ctx-size", 0, 2**31 - 1, settings.get("ctx_size", SERVER_DEFAULTS["ctx_size"]), step=128)
        self._n_predict = self._int_field(basic, "--n-predict", -2, 2**31 - 1, settings.get("n_predict", SERVER_DEFAULTS["n_predict"]), step=64)
        self._parallel = self._int_field(basic, "--parallel", -1, 2**31 - 1, settings.get("parallel", SERVER_DEFAULTS["parallel"]))
        self._port = self._int_field(basic, "--port", 1, 65535, settings.get("port", SERVER_DEFAULTS["port"]))
        self._update_context_availability()
        layout.addLayout(basic)

        toggle = QToolButton()
        toggle.setCheckable(True)
        toggle.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        toggle.setArrowType(Qt.ArrowType.RightArrow)
        toggle.setText(t("label_advanced_params"))
        layout.addWidget(toggle)
        more = QWidget()
        more.hide()
        advanced = QFormLayout(more)
        advanced.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(more)

        def toggle_advanced(opened):
            toggle.setArrowType(Qt.ArrowType.DownArrow if opened else Qt.ArrowType.RightArrow)
            more.setVisible(opened)

        toggle.toggled.connect(toggle_advanced)

        self._temperature = self._float_field(0.0, 100.0)
        advanced.addRow("temperature", self._temperature)
        self._optional = {}
        top_k = QSpinBox()
        top_k.setRange(-1, 2**31 - 1)
        for key, field in (
            ("top_p", self._float_field(0.0, 1.0)),
            ("top_k", top_k),
            ("min_p", self._float_field(0.0, 1.0)),
            ("repeat_penalty", self._float_field(0.0, 100.0)),
        ):
            enabled = QCheckBox(t("override_enable"))
            enabled.toggled.connect(field.setEnabled)
            row = QHBoxLayout()
            row.addWidget(enabled)
            row.addWidget(field, 1)
            advanced.addRow(key, row)
            self._optional[key] = (enabled, field)

        self._no_prefill = QCheckBox()
        advanced.addRow("--no-prefill-assistant", self._no_prefill)
        self._cache_ram = self._int_field(advanced, "--cache-ram", -1, 2**31 - 1, settings.get("cache_ram", SERVER_DEFAULTS["cache_ram"]))
        self._flusher_section = QWidget()
        flusher_layout = QVBoxLayout(self._flusher_section)
        flusher_layout.setContentsMargins(0, 8, 0, 0)
        self._flusher_link = QLabel(
            '<a href="https://github.com/ys-j/YoutubeLiveChatFlusher">YoutubeLiveChatFlusher</a>'
        )
        self._flusher_link.setOpenExternalLinks(True)
        flusher_layout.addWidget(self._flusher_link)
        flusher_layout.addWidget(QLabel("Recommended:--parallel>=3\nRequest Method: GET\nResponse Style: Google Translate"))
        flusher_layout.addWidget(QLabel("Flusher URL"))
        url_row = QHBoxLayout()
        self._flusher_url = QLineEdit()
        self._flusher_url.setReadOnly(True)
        url_row.addWidget(self._flusher_url, 1)
        copy_button = QPushButton(t("local_copy_link"))
        copy_button.clicked.connect(lambda: QApplication.clipboard().setText(self._flusher_url.text()))
        url_row.addWidget(copy_button)
        flusher_layout.addLayout(url_row)
        advanced.addRow(self._flusher_section)
        self._port.valueChanged.connect(self._refresh_flusher_url)
        self._refresh_flusher_url()

        self._load_model_options()
        self._model_combo.currentTextChanged.connect(self._change_model)

    def set_flusher_languages(self, source_lang, target_lang):
        self._flusher_source_lang = source_lang
        self._flusher_target_lang = target_lang
        self._refresh_flusher_url()

    def _refresh_flusher_url(self):
        self._flusher_section.setVisible(self._model in PLAMO_MODELS)
        url = flusher_url(self._port.value(), self._flusher_source_lang, self._flusher_target_lang)
        self._flusher_url.setText(url)
        self._flusher_url.setCursorPosition(0)


    def _load_model_options(self):
        options = sampling_options(self._model, self._model_options)
        with QSignalBlocker(self._temperature), QSignalBlocker(self._no_prefill):
            self._temperature.setValue(options["temperature"])
            self._no_prefill.setChecked(options["no_prefill_assistant"])
        for key, (enabled, field) in self._optional.items():
            value = options[key]
            with QSignalBlocker(enabled), QSignalBlocker(field):
                enabled.setChecked(value is not None)
                field.setEnabled(value is not None)
                field.setValue(HY_MT_OPTIONS[key] if value is None else value)

    def _sampling_options(self):
        options = {
            "temperature": self._temperature.value(),
            "no_prefill_assistant": self._no_prefill.isChecked(),
        }
        for key, (enabled, field) in self._optional.items():
            options[key] = field.value() if enabled.isChecked() else None
        return options

    def _update_context_availability(self):
        self._context_turns.setEnabled(True)
        self._glossary_edit.setEnabled(True)
        self._glossary_browse.setEnabled(True)
        self._update_glossary_buttons()
        self._port.setToolTip("PLaMo Google-style /translate port." if self._model in PLAMO_MODELS else "")
        self._context_turns.setToolTip(t("context_turns_hint"))

    def _update_glossary_buttons(self):
        has_path = bool(self._glossary_edit.text().strip())
        self._glossary_open_folder.setEnabled(has_path)
        self._glossary_open.setEnabled(has_path)
        self._glossary_update.setEnabled(True)

    def _open_glossary_folder(self):
        value = self._glossary_edit.text().strip()
        if not value:
            return
        try:
            # Use the same relative-path resolution as the glossary compiler.
            directory = glossary_path(value).absolute().parent
            if not directory.is_dir():
                raise FileNotFoundError(str(directory))
            if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(directory))):
                raise OSError(str(directory))
        except (OSError, RuntimeError, ValueError) as error:
            SilentMessageBox.warning(self._glossary_section.window(), t("local_open_folder"),
                                t("local_open_failed").format(error=error))

    def _open_glossary(self):
        value = self._glossary_edit.text().strip()
        if not value:
            return
        try:
            source = glossary_path(value).absolute()
            if not source.is_file():
                raise FileNotFoundError(str(source))
            # Do not execute common program, script or shortcut file types
            # through their shell association. Glossary parsing remains suffix-independent.
            if source.suffix.lower() in {
                ".exe", ".com", ".bat", ".cmd", ".ps1", ".psm1", ".vbs", ".vbe",
                ".js", ".jse", ".wsf", ".wsh", ".hta", ".msi", ".msp", ".msix",
                ".appx", ".scr", ".cpl", ".lnk", ".url", ".reg", ".pif", ".py", ".pyw",
            }:
                raise ValueError(t("glossary_open_unsafe"))
            if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(source))):
                raise OSError(t("glossary_open_no_association").format(path=source))
        except (OSError, RuntimeError, ValueError) as error:
            SilentMessageBox.warning(self._glossary_section.window(), t("glossary_open"),
                                t("glossary_open_failed").format(error=error))

    def _request_glossary_update(self):
        self.glossary_update_requested.emit(self._glossary_edit.text().strip())

    def _choose_glossary(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select glossary", self._glossary_edit.text(),
                                             "All files (*)")
        if path:
            self._glossary_edit.setText(path)

    def _change_model(self, model):
        self._model_options[sampling_key(self._model)] = self._sampling_options()
        self._model = model
        self._refresh_flusher_url()
        self._update_context_availability()
        self._load_model_options()
        self._check_model()
        self.model_changed.emit()

    def selected_model(self):
        return self._model

    def get_settings(self):
        return {
            "llama_path": self._custom_path(self._runtime_edit),
            "model_path": self._custom_path(self._model_edit),
            "model": self._model,
            "context_turns": self._context_turns.value(),
            "glossary_path": self._glossary_edit.text().strip(),
            "ctx_size": self._ctx_size.value(),
            "n_predict": self._n_predict.value(),
            "parallel": self._parallel.value(),
            "port": self._port.value(),
            "cache_ram": self._cache_ram.value(),
            "model_options": {**self._model_options, sampling_key(self._model): self._sampling_options()},
        }

    def showEvent(self, event):
        super().showEvent(event)
        self._check_runtime()
        self._check_model()

    def hideEvent(self, event):
        self.cancel_confirmation()
        super().hideEvent(event)

    @staticmethod
    def _interpret_build(output):
        build = _build_number(output) if output is not None else None
        if build is None:
            return RuntimeStatus(False, "red", t("local_version_failed"))
        if build < MIN_LLAMA_BUILD:
            warning = t("local_version_old").format(build=build, minimum=MIN_LLAMA_BUILD)
            return RuntimeStatus(True, "yellow", warning, warn_once=True)
        return RuntimeStatus(True, "green", t("local_version_ok").format(build=build))

    def _missing_model_targets(self):
        if not self._check_model():
            return (DownloadTarget("model", "local_download", self._model_light, self._download_model),)
        return ()

    def _check_model(self):
        try:
            exists = (self._directory(self._model_edit) / self._model).is_file()
        except (OSError, RuntimeError, ValueError):
            exists = False
        key = "local_model_found" if exists else "local_model_missing"
        self._set_light(self._model_light, "green" if exists else "red", t(key).format(filename=self._model))
        return exists


    def _download_model(self):
        self._show_download(MODEL_ASSETS[self._model], self._model_edit)
        self._check_model()

