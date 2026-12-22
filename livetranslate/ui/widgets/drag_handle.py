"""Overlay header, model and language selectors."""

from livetranslate.config.defaults import OVERLAY_DEFAULTS

from PyQt6.QtCore import Qt, pyqtSignal, pyqtSlot
from PyQt6.QtGui import QAction, QCursor, QFont
from PyQt6.QtWidgets import (
    QCheckBox, QComboBox, QGridLayout, QHBoxLayout, QLabel, QPushButton,
    QSizePolicy, QVBoxLayout, QWidget,
)
from livetranslate.i18n import t
from livetranslate.ui.layout_cache import CachedHintMixin


_BTN_CSS = """
    QPushButton {
        background: rgba(255,255,255,20);
        border: 1px solid rgba(255,255,255,40);
        border-radius: 3px;
        color: #aaa;
        font-size: 11px;
        padding: 0 6px;
    }
    QPushButton:hover {
        background: rgba(255,255,255,40);
        color: #ddd;
    }
"""

def _invert_button_background(css, normal, hover):
    """Swap only background colors, preserving the border and text styles."""
    return (css.replace(f"background: {normal};", "background: __swap__;", 1)
            .replace(f"background: {hover};", f"background: {normal};", 1)
            .replace("background: __swap__;", f"background: {hover};", 1))


class _CachedLabel(CachedHintMixin, QLabel):
    pass


class _CachedCheckBox(CachedHintMixin, QCheckBox):
    pass


class _CachedComboBox(CachedHintMixin, QComboBox):
    pass


class _ActionButton(CachedHintMixin, QPushButton):
    """Keep the compact overlay style while dispatching a shared QAction."""

    def __init__(self, text, *, highlight_checked=False):
        super().__init__(text)
        self._action = None
        self._highlight_checked = highlight_checked
        self.setFixedHeight(20)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setFont(QFont("Consolas", 8))
        self.setStyleSheet(_BTN_CSS)

    def bind_action(self, action):
        self._action = action
        self.clicked.connect(action.trigger)
        action.changed.connect(self._sync)
        action.destroyed.connect(self._action_destroyed)
        self._sync()

    @pyqtSlot()
    def _sync(self):
        action = self._action
        if action is None:
            return
        self.setEnabled(action.isEnabled())
        if self._highlight_checked:
            css = _BTN_CSS
            if action.isChecked():
                normal = "rgba(80,180,80,60)"
                hover = "rgba(80,180,80,120)"
                css = _invert_button_background(
                    css.replace("rgba(255,255,255,20)", normal).replace(
                        "rgba(255,255,255,40)", hover
                    ), normal, hover
                )
            self.setStyleSheet(css)

    @pyqtSlot()
    def _action_destroyed(self):
        self._action = None
        self.setEnabled(False)


class _DragArea(QWidget):
    """Small draggable area (title + grip)."""

    drag_finished = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCursor(QCursor(Qt.CursorShape.SizeAllCursor))
        self._drag_pos = None

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = (
                event.globalPosition().toPoint()
                - self.window().frameGeometry().topLeft()
            )

    def mouseMoveEvent(self, event):
        if self._drag_pos and event.buttons() & Qt.MouseButton.LeftButton:
            self.window().move(event.globalPosition().toPoint() - self._drag_pos)

    def mouseReleaseEvent(self, event):
        if self._drag_pos:
            self._drag_pos = None
            self.drag_finished.emit()


_COMBO_CSS = """
    QComboBox {
        background: rgba(255,255,255,20);
        border: 1px solid rgba(255,255,255,40);
        border-radius: 3px;
        color: #aaa;
        font-size: 11px;
        padding: 0 4px;
    }
    QComboBox:hover { background: rgba(255,255,255,40); color: #ddd; }
    QComboBox::drop-down { border: none; width: 14px; }
    QComboBox::down-arrow { image: none; border: none; }
    QComboBox QAbstractItemView {
        background: #2a2a3a; color: #ccc; selection-background-color: #444;
    }
"""

_CHECK_CSS = (
    "QCheckBox { color: #888; background: transparent; spacing: 3px; }"
    "QCheckBox::indicator { width: 12px; height: 12px; }"
)


class DragHandle(QWidget):
    """Top bar with actions, checkboxes and two quick-selection rows."""

    clear_clicked = pyqtSignal()
    mode_changed = pyqtSignal(str)  # "full" or "compact"
    position_changed = pyqtSignal()

    def __init__(self, parent=None, *, metrics=None):
        super().__init__(parent)
        self._mode = "full"

        outer = QVBoxLayout(self)
        outer.setContentsMargins(8, 2, 8, 2)
        outer.setSpacing(2)

        # Row 1: drag title + action buttons
        row1 = QHBoxLayout()
        row1.setContentsMargins(0, 0, 0, 0)
        row1.setSpacing(3)

        drag = _DragArea()
        drag.drag_finished.connect(self.position_changed)
        drag.setStyleSheet("background: transparent;")
        drag_layout = QHBoxLayout(drag)
        drag_layout.setContentsMargins(0, 0, 4, 0)
        drag_layout.setSpacing(6)

        title = _CachedLabel("\u2630 LiveTranslate")
        title.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        title.setStyleSheet("color: #aaa; background: transparent;")
        title.set_hint_cache(metrics, "title")
        drag_layout.addWidget(title)
        drag_layout.addStretch()
        row1.addWidget(drag, 1)

        # Shared action views keep their short labels and original styling.
        hide_btn = _ActionButton(t("hide"))
        row1.addWidget(hide_btn)

        self._subtitle_btn = _ActionButton(t("subtitle"), highlight_checked=True)
        row1.addWidget(self._subtitle_btn)

        self._clear_btn = _ActionButton(t("clear"))
        self._clear_btn.clicked.connect(self.clear_clicked.emit)
        row1.addWidget(self._clear_btn)

        self._mode_btn = _ActionButton(t("mode_full"))
        self._mode_btn.clicked.connect(self._toggle_mode)
        row1.addWidget(self._mode_btn)

        settings_btn = _ActionButton(t("settings"))
        row1.addWidget(settings_btn)
        glossary_btn = _ActionButton(t("tray_glossary"))
        row1.addWidget(glossary_btn)

        quit_btn = _ActionButton(t("quit"))

        normal = "rgba(200,60,60,60)"
        hover = "rgba(200,60,60,120)"
        quit_btn.setStyleSheet(
            _invert_button_background(
                _BTN_CSS.replace("rgba(255,255,255,20)", normal).replace(
                    "rgba(255,255,255,40)", hover
                ), normal, hover
            )
        )
        row1.addWidget(quit_btn)
        self._action_buttons = {
            "hide": hide_btn, "subtitle": self._subtitle_btn,
            "settings": settings_btn, "glossary": glossary_btn, "quit": quit_btn,
        }
        for button in self._action_buttons.values():
            button.setEnabled(False)  # Enabled by bind_actions before startup.

        for role, button in {**self._action_buttons, "clear": self._clear_btn,
                             "mode": self._mode_btn}.items():
            button.set_hint_cache(metrics, "button:" + role)

        outer.addLayout(row1)

        # Expanded controls: checkboxes and two language/model rows
        self._row2_widget = QWidget()
        self._row2_widget.setStyleSheet("background: transparent;")
        row2_outer = QVBoxLayout(self._row2_widget)
        row2_outer.setContentsMargins(0, 0, 0, 0)
        row2_outer.setSpacing(2)

        # Row 2a: checkboxes
        row2a = QHBoxLayout()
        row2a.setContentsMargins(0, 0, 0, 0)
        row2a.setSpacing(6)

        self.option_actions = {}
        for key, label in (
            ("click_through", "click_through"),
            ("topmost", "top_most"),
            ("auto_scroll", "auto_scroll"),
            ("taskbar", "taskbar"),
        ):
            action = QAction(t(label), self, checkable=True)
            action.setChecked(OVERLAY_DEFAULTS[key])
            self.option_actions[key] = action
            check = _CachedCheckBox(action.text())
            check.setFont(QFont("Consolas", 8))
            check.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            check.setStyleSheet(_CHECK_CSS)
            check.setChecked(action.isChecked())
            check.clicked.connect(action.trigger)
            action.toggled.connect(check.setChecked)
            check.set_hint_cache(metrics, "check:" + key)
            row2a.addWidget(check)

        row2a.addStretch()
        row2_outer.addLayout(row2a)

        # Source + ASR Model, then Target + Translation Model.
        selection_grid = QGridLayout()
        selection_grid.setContentsMargins(0, 0, 0, 0)
        selection_grid.setHorizontalSpacing(4)
        selection_grid.setVerticalSpacing(2)

        def add_selector(row, column, label):
            lbl = _CachedLabel(label)
            lbl.setFont(QFont("Consolas", 8))
            lbl.setStyleSheet("color: #888; background: transparent;")
            lbl.set_hint_cache(metrics, f"label:{row}:{column}")
            selection_grid.addWidget(lbl, row, column)
            combo = _CachedComboBox()
            combo.setFixedHeight(18)
            combo.setFont(QFont("Consolas", 8))
            combo.setStyleSheet(_COMBO_CSS)
            combo.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            # Long GGUF/API names must not force the overlay wider.
            combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
            combo.setMinimumContentsLength(6)
            combo.set_hint_cache(metrics, f"combo:{row}:{column}")
            selection_grid.addWidget(combo, row, column + 1)
            return combo

        self._source_lang = add_selector(0, 0, t("source_label"))
        self._asr_model_combo = add_selector(0, 2, t("tray_menu_asr_model") + ":")
        self._target_lang = add_selector(1, 0, t("target_label"))
        self._model_combo = add_selector(1, 2, t("tray_menu_translation_model") + ":")
        selection_grid.setColumnStretch(1, 2)
        selection_grid.setColumnStretch(3, 3)
        row2_outer.addLayout(selection_grid)
        outer.addWidget(self._row2_widget)
        hint = outer.sizeHint() if metrics is None else metrics.size("header-full", outer.sizeHint)
        if hint.height() <= 0:
            hint = outer.sizeHint()
        self.setFixedHeight(hint.height())

    @property
    def selection_combos(self):
        return {
            "asr_language": self._source_lang,
            "asr_model": self._asr_model_combo,
            "target_language": self._target_lang,
            "translation_model": self._model_combo,
        }

    def bind_actions(self, **actions):
        for key, action in actions.items():
            self._action_buttons[key].bind_action(action)

    @property
    def auto_scroll(self) -> bool:
        return self.option_actions["auto_scroll"].isChecked()

    def _toggle_mode(self):
        new_mode = "compact" if self._mode == "full" else "full"
        self._apply_mode(new_mode)
        self.mode_changed.emit(new_mode)

    def _apply_mode(self, mode: str):
        self._mode = mode
        compact = mode == "compact"
        self._row2_widget.setVisible(not compact)
        self._clear_btn.setVisible(not compact)
        self._subtitle_btn.setVisible(not compact)
        self._mode_btn.setText(t("mode_compact") if compact else t("mode_full"))
        self.layout().invalidate()
        self.setFixedHeight(self.layout().sizeHint().height())
