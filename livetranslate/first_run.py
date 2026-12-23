"""Standalone initial navigation. No inference pipeline or terminal tabs here."""

from copy import deepcopy
from enum import Enum, auto
from threading import Event, Thread
import sys

from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QLibraryInfo, QTranslator
from PyQt6.QtGui import QFont, QIcon
from PyQt6.QtWidgets import (
    QApplication, QDialog, QDialogButtonBox, QLabel, QProgressBar, QVBoxLayout,
)

from livetranslate.config.defaults import DEFAULT_UI_FONT_SIZE, STARTUP_CONFIG, USER_DEFAULTS
from livetranslate.config.first_run import build_plan, detect_hardware
from livetranslate.i18n import get_lang, t
from livetranslate.launch_entry import RESTART_EXIT_CODE
from livetranslate.paths import RESOURCE_DIR, SETTINGS_FILE, initialize_layout
from livetranslate.translation.local.downloads import DownloadCancelled, download_asset
from livetranslate.ui.message_box import SilentMessageBox


def _choose(message, options, *, default=None):
    dialog = QDialog()
    dialog.setWindowTitle(t("window_setup"))
    layout = QVBoxLayout(dialog)
    label = QLabel(message)
    label.setTextFormat(Qt.TextFormat.PlainText)
    label.setWordWrap(True)
    layout.addWidget(label)
    buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Cancel)
    buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(t("local_cancel"))
    buttons.rejected.connect(dialog.reject)
    selected = [None]
    for value, caption in options:
        button = buttons.addButton(caption, QDialogButtonBox.ButtonRole.ActionRole)
        def select(_checked=False, choice=value):
            selected[0] = choice
            dialog.accept()
        button.clicked.connect(select)
        if value == default:
            button.setDefault(True)
            button.setFocus()
    layout.addWidget(buttons)
    dialog.resize(470, dialog.sizeHint().height())
    if dialog.exec() == QDialog.DialogCode.Accepted:
        return selected[0]
    return None


class _SetupTask(QDialog):
    """A cancellable background probe/download task; join before leaving setup."""
    status = pyqtSignal(str)
    progress = pyqtSignal(int)
    task_finished = pyqtSignal(str, object)

    def __init__(self, task, initial_status):
        super().__init__()
        self._task = task
        self._cancelled = Event()
        self._thread = None
        self.outcome = "cancelled"
        self.result = None
        self.setWindowTitle(t("window_setup"))
        layout = QVBoxLayout(self)
        self._label = QLabel(initial_status)
        self._label.setTextFormat(Qt.TextFormat.PlainText)
        self._label.setWordWrap(True)
        layout.addWidget(self._label)
        self._bar = QProgressBar()
        self._bar.setRange(0, 0)
        layout.addWidget(self._bar)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Cancel)
        self._cancel_button = buttons.button(QDialogButtonBox.StandardButton.Cancel)
        self._cancel_button.setText(t("local_cancel"))
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.status.connect(self._set_status)
        self.progress.connect(self._set_progress)
        self.task_finished.connect(self._complete)
        self.resize(530, self.sizeHint().height())

    def _start(self):
        self._thread = Thread(target=self._run, name="FirstRunSetup")
        self._thread.start()

    def _run(self):
        try:
            value = self._task(self._cancelled, self.status.emit, self.progress.emit)
            if self._cancelled.is_set():
                raise DownloadCancelled
        except DownloadCancelled:
            self.task_finished.emit("cancelled", None)
        except Exception as error:
            self.task_finished.emit("error", str(error))
        else:
            self.task_finished.emit("ok", value)

    def _set_status(self, message):
        if not self._cancelled.is_set():
            self._label.setText(message)

    def _set_progress(self, value):
        self._bar.setRange(0, 0 if value < 0 else 100)
        if value >= 0:
            self._bar.setValue(value)

    def _complete(self, outcome, value):
        self.outcome = "cancelled" if self._cancelled.is_set() else outcome
        self.result = value
        self.done(QDialog.DialogCode.Accepted if self.outcome == "ok" else QDialog.DialogCode.Rejected)

    def reject(self):
        self._cancelled.set()
        self._label.setText(t("local_cancelling"))
        self._cancel_button.setEnabled(False)

    def execute(self):
        QTimer.singleShot(0, self._start)
        try:
            self.exec()
        finally:
            self._cancelled.set()
            if self._thread is not None:
                self._thread.join()
        return self.outcome, self.result


def _install(plan, cancelled, status, progress):
    total = len(plan.targets)
    for index, target in enumerate(plan.targets, 1):
        if cancelled.is_set():
            raise DownloadCancelled
        asset = target.asset
        title = f"{index}/{total} — {asset.filename}" + (f" ({asset.size})" if asset.size else "")
        status(f"{title}\n{t('local_downloading')}")
        progress(-1)

        def installing(title=title):
            status(f"{title}\n{t('local_installing')}")
            progress(-1)

        try:
            download_asset(asset, target.directory, cancelled, progress, installing)
        except DownloadCancelled:
            raise
        except Exception as error:
            raise OSError(f"{asset.filename}: {error}") from error


class _SetupOutcome(Enum):
    CUSTOM = auto()


def _quick_setup():
    outcome, hardware = _SetupTask(
        lambda *_: detect_hardware(), t("setup_detect_gpu"),
    ).execute()
    if outcome == "cancelled":
        return None
    if outcome == "error":
        SilentMessageBox.warning(None, t("window_setup"), t("setup_detect_failed").format(error=hardware))
        return _SetupOutcome.CUSTOM
    version = ".".join(map(str, hardware.cuda)) if hardware.cuda is not None else None
    if hardware.cuda is not None and hardware.cuda < (12, 4):
        SETTINGS_FILE.unlink(missing_ok=True)
        SilentMessageBox.warning(None, t("window_setup"), t("setup_cuda_unsupported").format(version=version))
        return 0
    cuda_choice = None
    if hardware.needs_cuda_choice:
        cuda_choice = _choose(
            t("setup_cuda_choice").format(version=version),
            (("13.5", "CUDA 13.5"), ("12.4", "CUDA 12.4")), default="12.4",
        )
        if cuda_choice is None:
            return None
    try:
        plan = build_plan(hardware, cuda_choice)
    except ValueError as error:
        SilentMessageBox.warning(None, t("window_setup"), t("setup_detect_failed").format(error=error))
        return _SetupOutcome.CUSTOM
    download_status = (
        t("setup_vulkan_download_start").format(name=hardware.name, memory=f"{hardware.vram_mib:g}")
        if version is None else t("setup_download_start").format(version=version, memory=hardware.vram_mib)
    )
    outcome, error = _SetupTask(
        lambda cancelled, status, progress: _install(plan, cancelled, status, progress),
        download_status,
    ).execute()
    if outcome == "cancelled":
        return None
    if outcome == "error":
        SilentMessageBox.warning(None, t("window_setup"), t("local_download_failed").format(error=error))
        return None

    # The sole settings write happens after every download completes.
    from livetranslate.config.service import SettingsService
    service = SettingsService(deepcopy(STARTUP_CONFIG), {})
    if not service.commit_changes(plan.settings_patch(), origin="setup", force_write=True):
        SilentMessageBox.warning(None, t("window_setup"), t("settings_save_failed"))
        return None
    return RESTART_EXIT_CODE


def _custom_setup(app):
    from livetranslate.ui.settings.panel import ControlPanel
    from livetranslate.ui.settings.runtime_validation import RuntimeProbe

    panel = ControlPanel(deepcopy(STARTUP_CONFIG), saved_settings={}, first_run=True)
    panel.setup_confirmed.connect(lambda: app.exit(RESTART_EXIT_CODE))
    panel.show()
    SilentMessageBox.information(panel, t("window_setup"), t("setup_custom_hint"))
    try:
        return app.exec()
    finally:
        panel.close()
        RuntimeProbe.shutdown_all()


def main():
    initialize_layout()
    # This module is only a first-run entry; never overwrite an existing setup.
    if SETTINGS_FILE.exists():
        return RESTART_EXIT_CODE
    app = QApplication(sys.argv)
    app.setFont(QFont(USER_DEFAULTS["ui_font_family"], DEFAULT_UI_FONT_SIZE))
    app.setWindowIcon(QIcon(str(RESOURCE_DIR / "app_icon.png")))
    translator = QTranslator(app)
    catalog = {"ja": "qtbase_ja", "zh_TW": "qtbase_zh_TW"}.get(get_lang())
    if catalog and translator.load(catalog, QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)):
        app.installTranslator(translator)

    while True:
        mode = _choose(
            t("setup_mode_hint"),
            (("quick", t("setup_quick")), ("custom", t("setup_custom"))),
            default="quick",
        )
        if mode is None:
            return 0
        if mode == "custom":
            return _custom_setup(app)
        result = _quick_setup()
        if result is _SetupOutcome.CUSTOM:
            return _custom_setup(app)
        if result is not None:
            return result


if __name__ == "__main__":
    sys.exit(main())
