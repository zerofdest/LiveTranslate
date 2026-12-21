"""Common asynchronous runtime probes and Settings Confirm/download workflow."""
from dataclasses import dataclass
from typing import Callable

from PyQt6 import sip
from PyQt6.QtCore import QCoreApplication, QProcess, QTimer
from PyQt6.QtWidgets import QLabel

from livetranslate.i18n import t
from livetranslate.ui.message_box import SilentMessageBox

PROBE_TIMEOUT_MS = 5000


@dataclass(frozen=True)
class RuntimeStatus:
    ready: bool
    color: str
    message: str
    warn_once: bool = False


@dataclass(frozen=True)
class DownloadTarget:
    name: str
    title_key: str
    light: QLabel
    download: Callable[[], None]


class RuntimeProbe:
    """Check required files and run --version; only the current probe may report."""

    # QProcess must outlive a Settings widget (tabs can be replaced while a
    # process is Starting or Running). Track active and retiring processes
    # until they have stopped, including canceled probes from old tabs.
    _processes = {}

    def __init__(self, owner, required_files, checking_key, interpret_version, on_result):
        self._owner = owner
        self._required_files = required_files
        self._checking_key = checking_key
        self._interpret_version = interpret_version
        self._on_result = on_result
        self._process = None
        self._timer = None
        self.generation = 0
        self._disposed = False
        owner.destroyed.connect(self._dispose)

    def _dispose(self, *_):
        # QObject.destroyed is emitted even when the widget is deleted without
        # a Hide event. Never deliver results to that widget again.
        self._disposed = True
        self.cancel()

    def cancel(self):
        self.generation += 1
        process, self._process = self._process, None
        timer, self._timer = self._timer, None
        if timer is not None and not sip.isdeleted(timer):
            timer.stop()
        if process is None or sip.isdeleted(process):
            return

        def finish_discard(state):
            if state == QProcess.ProcessState.NotRunning:
                self._processes.pop(process, None)
                process.deleteLater()
            elif state == QProcess.ProcessState.Running:
                process.kill()

        # Invalidate callbacks before killing; they can run synchronously.
        # A canceled Starting process is retained and killed if it starts.
        process.stateChanged.connect(finish_discard)
        finish_discard(process.state())

    @classmethod
    def shutdown_all(cls):
        """Reap version probes after the Qt event loop stops, before teardown."""
        for process, probe in list(cls._processes.items()):
            if process is probe._process:
                probe.cancel()
        for process in list(cls._processes):
            if not sip.isdeleted(process) and process.state() != QProcess.ProcessState.NotRunning:
                # Cancel has requested kill (including a deferred kill on
                # Starting -> Running). Waiting here doesn't block the GUI.
                process.waitForFinished(-1)

    def check(self):
        self.cancel()
        if self._disposed or sip.isdeleted(self._owner):
            return
        # The first file is the executable being probed. Later files are
        # required companions (e.g. llama-server.exe).
        problem = self._required_files[0][1]
        try:
            directory = self._owner._directory(self._owner._runtime_edit)
            for filename, problem in self._required_files:
                if not (directory / filename).is_file():
                    break
            else:
                problem = None
        except (OSError, RuntimeError, ValueError):
            pass
        if problem is not None:
            self._on_result(RuntimeStatus(False, "red", t(problem)))
            return

        executable = directory / self._required_files[0][0]
        self._owner._set_light(self._owner._runtime_light, "gray", t(self._checking_key))
        # Application-owned, not widget-owned: deleting a tab must never
        # destroy a QProcess before its child executable has exited.
        process = QProcess(QCoreApplication.instance())
        self._process = process
        self._processes[process] = self
        process.destroyed.connect(lambda *_: self._processes.pop(process, None))
        process.setWorkingDirectory(str(executable.parent))
        process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        process.finished.connect(lambda code, status: self._finish(
            process, code == 0 and status == QProcess.ExitStatus.NormalExit))
        process.errorOccurred.connect(lambda _: self._finish(process, False))
        timer = self._timer = QTimer(process)
        timer.setSingleShot(True)
        # Report timeout as failure even if a child exits normally during kill.
        timer.timeout.connect(lambda: self._finish(process, False))
        timer.start(PROBE_TIMEOUT_MS)
        process.start(str(executable), ["--version"])

    def _finish(self, process, succeeded):
        if (process is not self._process or self._disposed
                or sip.isdeleted(process) or sip.isdeleted(self._owner)):
            return
        output = (bytes(process.readAllStandardOutput()).decode("utf-8", "replace")
                  if succeeded else None)
        self.cancel()
        self._on_result(self._interpret_version(output))


class RuntimeConfirmation:
    """Mixin for local settings widgets; engines supply only version and model policies."""

    def _setup_runtime_validation(self, *, required_files, catalog, checking_key, interpret_version):
        self._confirmation_downloads = None
        self._runtime_catalog = catalog
        self._warned_versions = set()
        self._runtime_probe = RuntimeProbe(
            self, required_files, checking_key, interpret_version, self._runtime_result)
        self._set_light(self._runtime_light, "red", t(required_files[0][1]))
        self._runtime_edit.textChanged.connect(self._invalidate_runtime)
        self._runtime_edit.editingFinished.connect(self._check_runtime)

    @property
    def _confirmation_active(self):
        return self._confirmation_downloads is not None

    def _invalidate_runtime(self):
        self._runtime_probe.cancel()
        self._set_light(self._runtime_light, "gray", t("local_check_on_focus_out"))
        self._complete_confirmation(False)

    def _check_runtime(self, *, confirming=False):
        if self._confirmation_active and not confirming:
            return
        if not self.isVisible() and not confirming:
            self._runtime_probe.cancel()
            return
        self._runtime_probe.check()

    def _runtime_result(self, status):
        self._set_light(self._runtime_light, status.color, status.message)
        if status.warn_once and (self.isVisible() or self._confirmation_active):
            key = (self._runtime_edit.text().strip(), status.message)
            if key not in self._warned_versions:
                self._warned_versions.add(key)
                generation = self._runtime_probe.generation
                if self._confirmation_active:
                    self.confirmation_problem.emit(self._runtime_light)
                SilentMessageBox.warning(self, t("local_download_update"), status.message)
                # A modal warning can dispatch cancellation or a new probe.
                if generation != self._runtime_probe.generation:
                    return
        self._continue_confirmation(status.ready)

    def _choose_runtime(self):
        asset = self._choose_runtime_asset(*self._runtime_catalog)
        if asset is not None:
            self._show_download(asset, self._runtime_edit)
            self._check_runtime()

    def check_for_confirmation(self):
        if self._confirmation_active:
            return
        self._confirmation_downloads = set()
        self._missing_model_targets()
        self._check_runtime(confirming=True)

    def _continue_confirmation(self, runtime_ready):
        downloads = self._confirmation_downloads
        if downloads is None:
            return
        model_targets = self._missing_model_targets()
        if not runtime_ready:
            target = DownloadTarget("runtime", "local_download_update",
                                    self._runtime_light, self._choose_runtime)
        elif model_targets:
            target = model_targets[0]
        else:
            self._complete_confirmation(True)
            return

        # Prompt for each missing target once per Confirm, including distinct
        # models with the same download title.
        if target.name in downloads:
            self._complete_confirmation(False)
            return
        downloads.add(target.name)
        self.confirmation_problem.emit(target.light)
        if self._confirmation_downloads is not downloads:
            return
        SilentMessageBox.warning(self, t(target.title_key), target.light.toolTip())
        if self._confirmation_downloads is downloads:
            target.download()
        if self._confirmation_downloads is downloads:
            self._check_runtime(confirming=True)

    def _complete_confirmation(self, ready):
        if self._confirmation_active:
            self._confirmation_downloads = None
            self.confirmation_checked.emit(ready)

    def cancel_confirmation(self):
        self._runtime_probe.cancel()
        self._complete_confirmation(False)
