"""Application-owned message dialogs without native notification sounds."""

from math import ceil

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QTextOption
from PyQt6.QtWidgets import (
    QDialog, QDialogButtonBox, QFrame, QHBoxLayout, QLabel, QStyle,
    QTextEdit, QVBoxLayout,
)


class SilentMessageBox(QDialog):
    """A visual alert using ordinary Qt widgets, not the system message box.

    The static methods mirror the message box operations used by LiveTranslate.
    No native alert, notification or sound API is invoked. All messages remain
    modal; their selected standard button is returned to the caller.
    """

    StandardButton = QDialogButtonBox.StandardButton

    def __init__(self, parent, title, message, icon, buttons, default_button=None, *, button_labels=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setWindowModality(Qt.WindowModality.ApplicationModal)
        self.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)

        layout = QVBoxLayout(self)
        row = QHBoxLayout()
        icon_label = QLabel()
        icon_label.setPixmap(self.style().standardIcon(icon).pixmap(36, 36))
        row.addWidget(icon_label, 0, Qt.AlignmentFlag.AlignTop)

        # Plain text preserves file paths, error details and line breaks.
        # Long errors wrap and scroll instead of stretching the dialog.
        self._message = QTextEdit(self)
        self._message.setReadOnly(True)
        self._message.setFrameShape(QFrame.Shape.NoFrame)
        self._message.setStyleSheet("QTextEdit { background: transparent; }")
        self._message.setWordWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
        self._message.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        self._message.setPlainText(str(message))
        screen = self.screen()
        area = screen.availableGeometry() if screen is not None else None
        max_width = min(520, max(180, area.width() - 100)) if area is not None else 520
        metrics = self._message.fontMetrics()
        natural_width = max((metrics.horizontalAdvance(line) for line in str(message).splitlines()), default=0)
        width = min(max_width, max(260, natural_width + 24))
        self._message.setFixedWidth(width)
        self._message.document().setTextWidth(max(1, width - 12))
        height = ceil(self._message.document().size().height()) + 12
        max_height = min(400, max(100, area.height() // 2)) if area is not None else 400
        self._message.setFixedHeight(min(max_height, max(48, height)))
        row.addWidget(self._message)
        layout.addLayout(row)

        self._buttons = QDialogButtonBox(buttons, parent=self)
        for button, label in (button_labels or {}).items():
            self._buttons.button(button).setText(label)
        self._buttons.clicked.connect(self._button_clicked)
        layout.addWidget(self._buttons)

        standard = self.StandardButton
        # Closing or pressing Escape must never authorize a Yes/No operation.
        self._escape_button = next(
            (button for button in (standard.No, standard.Cancel, standard.Close, standard.Ok)
             if buttons & button),
            standard.NoButton,
        )
        if default_button is None:
            default_button = next(
                (button for button in (standard.Ok, standard.Yes, standard.No, standard.Cancel)
                 if buttons & button),
                self._escape_button,
            )
        button = self._buttons.button(default_button)
        if button is not None:
            button.setDefault(True)
            button.setFocus()

    def _button_clicked(self, button):
        self.done(self._buttons.standardButton(button).value)

    def reject(self):
        self.done(self._escape_button.value)

    @classmethod
    def _show(cls, parent, title, message, icon, buttons, default_button=None, *, button_labels=None):
        dialog = cls(parent, title, message, icon, buttons, default_button, button_labels=button_labels)
        try:
            return cls.StandardButton(dialog.exec())
        finally:
            dialog.deleteLater()

    @classmethod
    def information(cls, parent, title, message, buttons=StandardButton.Ok, default_button=None):
        return cls._show(parent, title, message, QStyle.StandardPixmap.SP_MessageBoxInformation,
                         buttons, default_button)

    @classmethod
    def warning(cls, parent, title, message, buttons=StandardButton.Ok, default_button=None):
        return cls._show(parent, title, message, QStyle.StandardPixmap.SP_MessageBoxWarning,
                         buttons, default_button)

    @classmethod
    def critical(cls, parent, title, message, buttons=StandardButton.Ok, default_button=None):
        return cls._show(parent, title, message, QStyle.StandardPixmap.SP_MessageBoxCritical,
                         buttons, default_button)

    @classmethod
    def question(cls, parent, title, message,
                 buttons=StandardButton.Yes | StandardButton.No, default_button=None, *, button_labels=None):
        return cls._show(parent, title, message, QStyle.StandardPixmap.SP_MessageBoxQuestion,
                         buttons, default_button, button_labels=button_labels)
