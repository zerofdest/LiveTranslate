"""Settings and downloads for local llama.cpp translation."""

from livetranslate.config.defaults import LOCAL_TRANSLATION_DEFAULTS, DEFAULT_SOURCE_LANGUAGE

import re
from threading import Event, Thread

from PyQt6.QtCore import QProcess, QSignalBlocker, QTimer, Qt, QUrl, pyqtSignal
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QProgressBar,
    QPushButton,
    QSpinBox,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from livetranslate.ui.message_box import SilentMessageBox
from livetranslate.i18n import t, DEFAULT_TARGET_LANGUAGE
from livetranslate.translation.plamo.client import flusher_url
from livetranslate.translation.plamo.glossary import glossary_path
from livetranslate.paths import resolve_user_path
from livetranslate.translation.local.config import (
    DEFAULT_LLAMA_DIR, DEFAULT_MODEL_DIR, HY_MT_OPTIONS,
    LLAMA_SERVER_EXECUTABLE, SERVER_DEFAULTS,
    sampling_key, sampling_options, selected_model,
)
from livetranslate.translation.local.catalog import LLAMA_EXECUTABLE, LLAMA_PACKAGES, LLAMA_RELEASE_URL, MIN_LLAMA_BUILD, MODEL_ASSETS, PLAMO_MODELS
from livetranslate.translation.local.downloads import DownloadCancelled, download_asset


def _build_number(output):
    match = re.search(r"\bbuild\s+b?(\d+)\b", output, re.IGNORECASE)
    if match is None:
        match = re.search(r"(?m)^\s*version:\s*(\d+)\s*\(", output)
    return int(match.group(1)) if match else None


class _DownloadDialog(QDialog):
    _progress = pyqtSignal(int)
    _installing = pyqtSignal()
    _finished = pyqtSignal(str, str)

    def __init__(self, parent, asset, directory):
        super().__init__(parent)
        self._asset = asset
        self._directory = directory
        self._cancel = None
        self._worker = None
        self.setWindowTitle(t("local_download"))
        layout = QVBoxLayout(self)

        layout.addWidget(QLabel(f"{asset.filename} ({asset.size})" if asset.size else asset.filename))
        url = QLineEdit(asset.url)
        url.setReadOnly(True)
        url.setCursorPosition(0)
        url_row = QHBoxLayout()
        url_row.addWidget(url, 1)
        copy_btn = QPushButton(t("local_copy_link"))
        copy_btn.clicked.connect(self._copy_link)
        self._copy_btn = copy_btn
        url_row.addWidget(copy_btn)
        layout.addLayout(url_row)
        if asset.sha256:
            checksum = QLineEdit(f"SHA-256: {asset.sha256}")
            checksum.setReadOnly(True)
            checksum.setCursorPosition(0)
            layout.addWidget(checksum)

        destination = QLabel(t("local_download_destination").format(path=directory))
        destination.setTextFormat(Qt.TextFormat.PlainText)
        destination.setWordWrap(True)
        layout.addWidget(destination)

        self._progress_bar = QProgressBar()
        self._progress_bar.hide()
        layout.addWidget(self._progress_bar)
        self._status = QLabel()
        self._status.setTextFormat(Qt.TextFormat.PlainText)
        self._status.setWordWrap(True)
        self._status.hide()
        layout.addWidget(self._status)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        self._close_btn = buttons.button(QDialogButtonBox.StandardButton.Close)
        self._close_btn.setText(t("local_close"))
        buttons.rejected.connect(self.reject)
        self._download_btn = buttons.addButton(t("local_auto_download"), QDialogButtonBox.ButtonRole.ActionRole)
        self._download_btn.clicked.connect(self._start)
        layout.addWidget(buttons)
        self._progress.connect(self._set_progress)
        self._installing.connect(self._show_installing)
        self._finished.connect(self._complete)
        self.resize(525, self.sizeHint().height())

    def _copy_link(self):
        QApplication.clipboard().setText(self._asset.url)
        self._copy_btn.setText(t("local_link_copied"))

    def _start(self):
        if not self._asset.sha256 and (self._directory / self._asset.filename).exists():
            answer = SilentMessageBox.question(
                self, t("local_download"),
                t("local_replace_model").format(filename=self._asset.filename),
                SilentMessageBox.StandardButton.Yes | SilentMessageBox.StandardButton.No,
                SilentMessageBox.StandardButton.No,
            )
            if answer != SilentMessageBox.StandardButton.Yes:
                return
        self._cancel = Event()
        self._download_btn.setEnabled(False)
        self._close_btn.setText(t("local_cancel"))
        self._status.setText(t("local_downloading"))
        self._status.show()
        self._progress_bar.setRange(0, 0)
        self._progress_bar.show()
        self._worker = Thread(target=self._run, args=(self._cancel,))
        self._worker.start()

    def _run(self, cancelled):
        try:
            download_asset(self._asset, self._directory, cancelled, self._progress.emit, self._installing.emit)
        except DownloadCancelled:
            self._finished.emit("local_download_cancelled", "")
        except Exception as error:
            self._finished.emit("local_download_failed", str(error))
        else:
            self._finished.emit("", "")

    def _set_progress(self, percent):
        if percent >= 0:
            self._progress_bar.setRange(0, 100)
            self._progress_bar.setValue(percent)

    def _show_installing(self):
        self._progress_bar.setRange(0, 0)
        if not self._cancel.is_set():
            self._status.setText(t("local_installing"))

    def _complete(self, message_key, error):
        self._cancel = None
        if not message_key:
            self.accept()
            return
        self._status.setText(t(message_key).format(error=error))
        self._progress_bar.hide()
        self._download_btn.setEnabled(True)
        self._close_btn.setEnabled(True)
        self._close_btn.setText(t("local_close"))

    def _abort_download(self):
        if self._cancel is not None:
            self._cancel.set()

    def stop_worker(self):
        self._abort_download()
        if self._worker is not None:
            self._worker.join()

    def reject(self):
        if self._cancel is None:
            super().reject()
        else:
            self._abort_download()
            self._status.setText(t("local_cancelling"))
            self._close_btn.setEnabled(False)


class LocalSettingsHelpers:
    """Shared controls, status lights and downloads for local engines."""

    def _add_path(self, layout, label_key, value, default, button_key, download):
        label = QLabel(t(label_key))
        layout.addWidget(label)
        row = QHBoxLayout()
        light = QLabel()
        light.setFixedSize(10, 10)
        row.addWidget(light)
        field = QLineEdit(value)
        field.setPlaceholderText(str(default))
        label.setBuddy(field)
        row.addWidget(field, 1)
        open_button = QPushButton(t("local_open_folder"))
        open_button.clicked.connect(lambda: self._open_path(field))
        row.addWidget(open_button)
        download_button = QPushButton(t(button_key))
        download_button.clicked.connect(download)
        row.addWidget(download_button)
        layout.addLayout(row)
        return field, light

    def _int_field(self, layout, label, minimum, maximum, value, *, step=1):
        field = QSpinBox()
        field.setRange(minimum, maximum)
        field.setSingleStep(step)
        field.setValue(value)
        layout.addRow(label, field)
        return field

    def _float_field(self, minimum, maximum):
        field = QDoubleSpinBox()
        field.setDecimals(3)
        field.setRange(minimum, maximum)
        field.setSingleStep(0.05)
        return field

    @staticmethod
    def _custom_path(field):
        path = field.text().strip()
        return "" if path == field.placeholderText() else path

    @staticmethod
    def _directory(field):
        return resolve_user_path(field.text().strip() or field.placeholderText())

    @staticmethod
    def _set_light(light, color, message):
        colors = {"gray": "#80868b", "red": "#d63a43", "yellow": "#dda000", "green": "#2c9d52"}
        light.setStyleSheet(f"background-color: {colors[color]}; border-radius: 5px;")
        light.setToolTip(message)
        light.setAccessibleName(message)

    def _discard_probe(self):
        process = self._probe_process
        self._probe_process = None
        if process is None:
            return
        if process.state() == QProcess.ProcessState.NotRunning:
            process.deleteLater()
            return

        def finish_discard(state):
            if state == QProcess.ProcessState.NotRunning:
                process.deleteLater()
            elif state == QProcess.ProcessState.Running:
                process.kill()

        process.stateChanged.connect(finish_discard)
        finish_discard(process.state())

    def _open_path(self, field):
        try:
            directory = self._directory(field)
            directory.mkdir(parents=True, exist_ok=True)
            if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(directory))):
                raise OSError(str(directory))
        except (OSError, RuntimeError, ValueError) as error:
            SilentMessageBox.warning(self, t("local_open_folder"), t("local_open_failed").format(error=error))

    def _choose_runtime_asset(self, assets, release_url, release_label):
        chooser = QDialog(self)
        chooser.setWindowTitle(t("local_download_update"))
        layout = QVBoxLayout(chooser)
        packages = QComboBox()
        for package in assets:
            packages.addItem(f"{package.filename} ({package.size})", package)
        packages.activated.connect(chooser.accept)
        layout.addWidget(packages)
        release = QLabel(f'<a href="{release_url}">{t(release_label)}</a>')
        release.setOpenExternalLinks(True)
        layout.addWidget(release)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText(t("local_continue"))
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(t("local_cancel"))
        buttons.accepted.connect(chooser.accept)
        buttons.rejected.connect(chooser.reject)
        layout.addWidget(buttons)
        try:
            return packages.currentData() if chooser.exec() == QDialog.DialogCode.Accepted else None
        finally:
            chooser.deleteLater()

    def _show_download(self, asset, field):
        try:
            directory = self._directory(field)
        except (OSError, RuntimeError, ValueError) as error:
            SilentMessageBox.warning(self, t("local_download"), t("local_download_failed").format(error=error))
            return
        dialog = _DownloadDialog(self, asset, directory)
        try:
            dialog.exec()
        finally:
            dialog.stop_worker()
            dialog.deleteLater()


class LocalTranslationSettings(LocalSettingsHelpers, QGroupBox):
    confirmation_checked = pyqtSignal(bool)
    model_changed = pyqtSignal()
    glossary_update_requested = pyqtSignal(str)

    def __init__(self, settings):
        super().__init__(t("group_llama_local"))
        self._flusher_source_lang = DEFAULT_SOURCE_LANGUAGE
        self._flusher_target_lang = DEFAULT_TARGET_LANGUAGE
        self._probe_process = None
        self._confirmation_downloads = None
        self._warned_builds = set()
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
        self._set_light(self._runtime_light, "red", t("local_llama_missing"))
        self._runtime_edit.textChanged.connect(self._invalidate_build)
        self._runtime_edit.editingFinished.connect(self._check_runtime)

        self._glossary_edit = QLineEdit(settings.get("glossary_path") or LOCAL_TRANSLATION_DEFAULTS["glossary_path"])
        self._glossary_edit.setPlaceholderText("Optional UTF-8 glossary file")
        self._glossary_browse = QPushButton("Browse...")
        self._glossary_browse.clicked.connect(self._choose_glossary)
        self._glossary_open_folder = QPushButton(t("local_open_folder"))
        self._glossary_open_folder.setToolTip("Open the folder containing the selected glossary file.")
        self._glossary_open_folder.clicked.connect(self._open_glossary_folder)
        self._glossary_update = QPushButton("Update")
        self._glossary_update.setToolTip("Validate and regenerate the selected model glossary when Settings is confirmed.")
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
        self._set_light(self._model_light, "red", t("local_model_missing").format(filename=self._model))
        self._model_edit.textChanged.connect(self._check_model)

        basic = QFormLayout()
        self._context_turns = self._int_field(
            basic, t("label_context_turns"), 0, 20, settings.get("context_turns", LOCAL_TRANSLATION_DEFAULTS["context_turns"]),
        )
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

    def check_for_confirmation(self):
        if self._confirmation_downloads is not None:
            return
        self._confirmation_downloads = set()
        self._check_model()
        self._check_runtime(confirming=True)

    def _complete_confirmation(self, ready):
        if self._confirmation_downloads is not None:
            self._confirmation_downloads = None
            self.confirmation_checked.emit(ready)

    def _continue_confirmation(self, runtime_ready):
        downloads = self._confirmation_downloads
        if downloads is None:
            return
        if not runtime_ready:
            title = "local_download_update"
            light = self._runtime_light
            download = self._choose_runtime
        elif not self._check_model():
            title = "local_download"
            light = self._model_light
            download = self._download_model
        else:
            self._complete_confirmation(True)
            return

        if title in downloads:
            self._complete_confirmation(False)
            return
        downloads.add(title)
        SilentMessageBox.warning(self, t(title), light.toolTip())
        if self._confirmation_downloads is downloads:
            download()
        if self._confirmation_downloads is downloads:
            self._check_runtime(confirming=True)


    def showEvent(self, event):
        super().showEvent(event)
        self._check_runtime()
        self._check_model()

    def cancel_confirmation(self):
        self._discard_probe()
        self._complete_confirmation(False)

    def hideEvent(self, event):
        self.cancel_confirmation()
        super().hideEvent(event)


    def _invalidate_build(self):
        self._discard_probe()
        self._set_light(self._runtime_light, "gray", t("local_check_on_focus_out"))
        self._complete_confirmation(False)

    def _check_runtime(self, *, confirming=False):
        if self._confirmation_downloads is not None and not confirming:
            return
        self._discard_probe()
        if not self.isVisible() and not confirming:
            return

        problem = "local_llama_missing"
        try:
            executable = self._directory(self._runtime_edit) / LLAMA_EXECUTABLE
            if executable.is_file():
                problem = "local_llama_server_missing"
                if executable.with_name(LLAMA_SERVER_EXECUTABLE).is_file():
                    problem = None
        except (OSError, RuntimeError, ValueError):
            pass
        if problem:
            self._set_light(self._runtime_light, "red", t(problem))
            self._continue_confirmation(False)
            return
        self._set_light(self._runtime_light, "gray", t("local_checking_version"))
        process = QProcess(self)
        self._probe_process = process
        process.setWorkingDirectory(str(executable.parent))
        process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        process.finished.connect(
            lambda code, status: self._show_build(process, code == 0 and status == QProcess.ExitStatus.NormalExit)
        )
        process.errorOccurred.connect(lambda _: self._show_build(process, False))
        timeout = QTimer(process)
        timeout.setSingleShot(True)
        timeout.timeout.connect(process.kill)
        timeout.start(5000)
        process.start(str(executable), ["--version"])

    def _show_build(self, process, succeeded):
        if process is not self._probe_process:
            return
        build = _build_number(bytes(process.readAllStandardOutput()).decode("utf-8", "replace")) if succeeded else None
        self._discard_probe()
        if build is None:
            self._set_light(self._runtime_light, "red", t("local_version_failed"))
        elif build < MIN_LLAMA_BUILD:
            warning = t("local_version_old").format(build=build, minimum=MIN_LLAMA_BUILD)
            self._set_light(self._runtime_light, "yellow", warning)
            check = (self._runtime_edit.text().strip(), build)
            if self.isVisible() and check not in self._warned_builds:
                self._warned_builds.add(check)
                SilentMessageBox.warning(self, t("local_download_update"), warning)
        else:
            self._set_light(self._runtime_light, "green", t("local_version_ok").format(build=build))
        self._continue_confirmation(build is not None)

    def _check_model(self):
        try:
            exists = (self._directory(self._model_edit) / self._model).is_file()
        except (OSError, RuntimeError, ValueError):
            exists = False
        key = "local_model_found" if exists else "local_model_missing"
        self._set_light(self._model_light, "green" if exists else "red", t(key).format(filename=self._model))
        return exists


    def _choose_runtime(self):
        asset = self._choose_runtime_asset(LLAMA_PACKAGES, LLAMA_RELEASE_URL, "local_release_page")
        if asset is not None:
            self._show_download(asset, self._runtime_edit)
            self._check_runtime()

    def _download_model(self):
        self._show_download(MODEL_ASSETS[self._model], self._model_edit)
        self._check_model()

