"""Window visibility actions and silent tray notifications."""

from collections import deque

from PyQt6 import sip
from PyQt6.QtCore import QEvent, QObject, Qt, QTimer, pyqtSignal, pyqtSlot
from PyQt6.QtGui import QAction, QGuiApplication
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout


class WindowVisibilityAction(QAction):
    """A window toggle with a checkmark or dynamic show/hide label."""

    def __init__(self, text, window, menu, *, visible_text=None):
        super().__init__(text, menu)
        self._window = window
        self._hidden_text = text
        self._visible_text = visible_text
        self.setCheckable(visible_text is None)
        self.sync()
        self.triggered.connect(self._toggle)
        window.installEventFilter(self)
        menu.aboutToShow.connect(self.sync)

    def detach(self):
        """Remove the filter while both the menu and its window are alive."""
        if sip.isdeleted(self):
            return
        window, self._window = self._window, None
        if window is not None and not sip.isdeleted(window):
            window.removeEventFilter(self)

    def _live_window(self):
        if sip.isdeleted(self):
            return None
        window = self._window
        return window if window is not None and not sip.isdeleted(window) else None

    def sync(self):
        # A minimized window is still open, just not on screen.
        window = self._live_window()
        if window is not None:
            if self.isCheckable():
                self.setChecked(window.isVisible())
            else:
                self.setText(self._visible_text if window.isVisible() else self._hidden_text)

    def eventFilter(self, watched, event):
        # A late Hide event must not touch an action whose C++ owner is gone.
        if sip.isdeleted(self):
            return False
        if watched is self._live_window() and event.type() in (
            QEvent.Type.Show, QEvent.Type.Hide
        ) and not event.spontaneous():
            self.sync()
        return False

    def _toggle(self, checked):
        window = self._live_window()
        if window is None:
            return
        visible = checked if self.isCheckable() else not window.isVisible()
        if visible:
            if window.isMinimized():
                window.showNormal()
            else:
                window.show()
            window.raise_()
        else:
            window.hide()
        self.sync()


class SilentTrayNotifications(QObject):
    """Display silent, non-activating popups near the system tray.

    QSystemTrayIcon.showMessage delegates sound to the operating system.
    Use a Qt-owned popup instead, without changing system sound settings.
    """
    requested = pyqtSignal(str, str, int, bool)

    def __init__(self, tray):
        super().__init__(tray)
        self._tray = tray
        self._pending = deque()
        self._popup = QFrame(
            None,
            Qt.WindowType.Tool
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.WindowDoesNotAcceptFocus,
        )
        self._popup.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self._popup.setAttribute(Qt.WidgetAttribute.WA_QuitOnClose, False)
        self._popup.setObjectName("silentTrayPopup")
        self._popup.setStyleSheet(
            "QFrame#silentTrayPopup { background: palette(window);"
            " border: 1px solid palette(mid); border-radius: 6px; }"
        )
        layout = QVBoxLayout(self._popup)
        layout.setContentsMargins(12, 8, 12, 12)
        row = QHBoxLayout()
        self._title = QLabel()
        self._title.setTextFormat(Qt.TextFormat.PlainText)
        font = self._title.font()
        font.setBold(True)
        self._title.setFont(font)
        row.addWidget(self._title, 1)
        dismiss = QPushButton("×")
        dismiss.setFixedSize(26, 26)
        dismiss.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        dismiss.clicked.connect(self._dismiss)
        row.addWidget(dismiss)
        layout.addLayout(row)
        self._message = QLabel()
        self._message.setTextFormat(Qt.TextFormat.PlainText)
        self._message.setWordWrap(True)
        self._message.setFixedWidth(300)
        layout.addWidget(self._message)

        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._dismiss)
        self.requested.connect(self._enqueue, Qt.ConnectionType.QueuedConnection)

    def show_message(self, title, message, duration_ms=3000, *, warning=False):
        # The queued signal also allows notifications from worker threads.
        self.requested.emit(title, message, duration_ms, warning)

    @pyqtSlot(str, str, int, bool)
    def _enqueue(self, title, message, duration_ms, warning):
        self._pending.append((title, message, duration_ms, warning))
        if not self._timer.isActive():
            self._show_next()

    def _show_next(self):
        if not self._pending:
            return
        title, message, duration_ms, warning = self._pending.popleft()
        self._title.setText(("⚠ " if warning else "") + title)
        self._message.setText(message)
        self._popup.adjustSize()

        tray_geometry = self._tray.geometry()
        screen = (
            QGuiApplication.screenAt(tray_geometry.center())
            if tray_geometry.isValid() else None
        ) or QGuiApplication.primaryScreen()
        if screen is not None:
            area = screen.availableGeometry()
            self._popup.move(
                max(area.left(), area.right() - self._popup.width() - 12),
                max(area.top(), area.bottom() - self._popup.height() - 12),
            )
        self._popup.show()
        self._timer.start(max(1, duration_ms))

    def _dismiss(self):
        self._timer.stop()
        self._popup.hide()
        self._show_next()
