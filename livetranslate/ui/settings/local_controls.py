"""Shared local-engine path controls and download dialogs."""
from threading import Event, Thread

from PyQt6.QtCore import Qt, QUrl, pyqtSignal
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (
    QApplication, QComboBox, QDialog, QDialogButtonBox, QDoubleSpinBox,
    QHBoxLayout, QLabel, QLineEdit, QProgressBar, QPushButton, QSpinBox, QVBoxLayout,
)

from livetranslate.i18n import t
from livetranslate.paths import resolve_user_path
from livetranslate.ui.message_box import SilentMessageBox
from livetranslate.translation.local.downloads import DownloadCancelled, download_asset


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


def show_asset_download(parent, asset, directory, *, auto_start=False):
    dialog = _DownloadDialog(parent, asset, directory)
    try:
        if auto_start:
            dialog._start()
        return dialog.exec() == QDialog.DialogCode.Accepted
    finally:
        dialog.stop_worker()
        dialog.deleteLater()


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
        show_asset_download(self, asset, directory)
