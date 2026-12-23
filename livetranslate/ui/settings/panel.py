
from livetranslate.config.defaults import USER_DEFAULTS, DEFAULT_SOURCE_LANGUAGE, API_MODEL_DEFAULTS
import logging
import os
from copy import deepcopy

from PyQt6.QtCore import QPoint, QSignalBlocker, QTimer, pyqtSignal
from PyQt6.QtGui import QFont, QFontDatabase
from PyQt6.QtWidgets import (
    QApplication,
    QColorDialog,
    QComboBox,
    QDoubleSpinBox,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QSpinBox,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from livetranslate.ui.message_box import SilentMessageBox
from livetranslate.translation.benchmark import run_benchmark
from livetranslate.ui.dialogs import (
    ModelEditDialog,
    available_screen_height,
    make_scroll_area,
)
from livetranslate.asr.local_settings import ASR_MODELS, CRISPASR_SETTINGS
from livetranslate.ui.settings.crispasr_local import CrispASRLocalSettings
from livetranslate.i18n import (
    t, SOURCE_LANGUAGES, TARGET_LANGUAGES, UI_LANGUAGES, get_lang,
    source_language_selection, source_languages_for_model,
)
from livetranslate.ui.settings.subtitle import SubtitleSettingsWidget
from livetranslate.subtitles.defaults import DEFAULT_SUBTITLE_WIN_SETTINGS, _merge_settings
from livetranslate.translation.local.config import LOCAL_BACKEND
from livetranslate.translation.local.catalog import MODEL_ASSETS, PLAMO_MODELS
from livetranslate.translation.prompts import (OPENAI_PROFILE, PLAMO_PROFILE, HYMT_PROFILE,
                        PROMPT_DEFAULTS, PROMPT_PRESETS, format_translation_prompt)
from livetranslate.ui.settings.translation_local import LocalTranslationSettings
from livetranslate.config.service import SettingsService, active_model_for
from livetranslate.paths import TRANSCRIPT_DIR

log = logging.getLogger("LiveTranslate.Panel")


class ControlPanel(QWidget):
    """Settings and monitoring panel."""

    _bench_result = pyqtSignal(str)
    setup_confirmed = pyqtSignal()

    def __init__(self, config, saved_settings=None, *, settings_service=None, first_run=False):
        super().__init__()
        self._config = config
        self._first_run = first_run
        self.setWindowTitle(t("window_control_panel"))
        self.setMinimumSize(480, 420)
        self.resize(520, min(650, available_screen_height(self)))

        self.settings_service = settings_service or SettingsService(config, saved_settings)
        self._startup_ui_lang = get_lang()
        self.reset_positions_provider = None
        self._confirmation_pending = False
        self._reload_draft = False
        self._reset_positions_pending = False
        self._glossary_update_pending = False
        if not self.settings_service.initialized:
            self.settings_service.initialize_effective()
        # Keep a lightweight QWidget for shared actions and dialog parenting.
        # Construct controls/drafts only when opened or needed for validation.
        self._tabs = None
        self._font_families = None
        self._initial_geometry_fitted = False
        self._track_geometry = False
        self._last_geometry = None
        self._pending_geometry = None
        self._geometry_timer = QTimer(self)
        self._geometry_timer.setSingleShot(True)
        self._geometry_timer.setInterval(500)
        self._geometry_timer.timeout.connect(self._save_window_geometry)
        self.settings_service.committed.connect(self._on_service_commit)
        self.settings_service.glossary_warning.connect(self._show_glossary_warning)
        self._bench_result.connect(self._on_bench_result)

    def _initialize_controls(self):
        self._draft_settings = self.settings_service.create_draft()
        layout = QVBoxLayout(self)
        self._tabs = self._build_tabs()
        layout.addWidget(self._tabs)
        self._collect_draft_settings()
        self._draft_baseline = deepcopy(self._draft_settings)
        self._reload_draft = False

        footer = QHBoxLayout()
        footer.addStretch()
        self._confirm_button = QPushButton(t("settings_confirm"))
        self._confirm_button.clicked.connect(self._confirm_settings)
        footer.addWidget(self._confirm_button)
        layout.addLayout(footer)

    def _build_tabs(self):
        tabs = QTabWidget()
        tabs.addTab(make_scroll_area(self._create_vad_tab(), horizontal=True), t("tab_vad_asr"))
        self._translation_tab = make_scroll_area(self._create_translation_tab(), horizontal=True)
        tabs.addTab(self._translation_tab, t("tab_translation"))
        tabs.addTab(make_scroll_area(self._create_style_tab(), horizontal=True), t("tab_style"))
        tabs.addTab(make_scroll_area(self._create_subtitle_tab(), horizontal=True), t("tab_subtitle"))
        tabs.addTab(self._create_benchmark_tab(), t("tab_benchmark"))
        tabs.addTab(make_scroll_area(self._create_transcript_tab(), horizontal=True), t("tab_transcript"))
        tabs.addTab(self._create_changelog_tab(), t("tab_changelog"))

        return tabs

    def _discard_draft(self):
        if self._tabs is None:
            return
        self._confirmation_pending = False
        self._reset_positions_pending = False
        self._glossary_update_pending = False
        self._crispasr_local.cancel_confirmation()
        self._local_translation.cancel_confirmation()
        self._subtitle_widget._debounce_timer.stop()
        self._confirm_button.setEnabled(True)
        self._tabs.setEnabled(True)
        self._reload_draft = True

    def _reload_settings_controls(self):
        if self._tabs is None:
            self._initialize_controls()
            return
        old = self._tabs
        current_tab = old.currentIndex()
        old.hide()
        # Hiding/reparenting can also trigger a last editingFinished probe.
        # Cancel the old widgets explicitly before replacing their references.
        self._crispasr_local.cancel_confirmation()
        self._local_translation.cancel_confirmation()
        self._draft_settings = self.settings_service.create_draft()
        self._tabs = self._build_tabs()
        self.layout().replaceWidget(old, self._tabs)
        old.setParent(None)
        old.deleteLater()
        self._tabs.setCurrentIndex(current_tab)
        self._tabs.show()
        self._collect_draft_settings()
        self._draft_baseline = deepcopy(self._draft_settings)
        self._reload_draft = False

    def setVisible(self, visible):
        # Install tabs before Qt propagates Show events to child widgets.
        # Their showEvent handlers perform runtime/model validation.
        opening = visible and not self.isVisible()
        if opening:
            self._track_geometry = False
        if visible:
            if self._tabs is None or self._reload_draft:
                self._reload_settings_controls()
            if self._font_families is None:
                self._font_families = QFontDatabase.families()
                for combo in (self._ui_font_combo, self._orig_font_combo, self._trans_font_combo):
                    family = combo.currentText()
                    with QSignalBlocker(combo):
                        combo.clear()
                        combo.addItems(self._font_families)
                        self._select_font_family(combo, family)
            if not self._initial_geometry_fitted:
                screen, saved_pos, saved_height = self._initial_window_geometry()
                self._fit_initial_width(screen)
                self._fit_height(screen, saved_height)
                self._place_window(screen, saved_pos)
        super().setVisible(visible)
        if opening:
            if not self._initial_geometry_fitted:
                # Native title bar/frame dimensions are available after show.
                if type(saved_height) is int and saved_height > 0 and screen is not None:
                    frame_height = self.frameGeometry().height() - self.height()
                    limit = screen.availableGeometry().height() - frame_height
                    self.resize(self.width(), max(self.minimumHeight(), min(saved_height, limit)))
                self._place_window(screen, saved_pos)
                self._initial_geometry_fitted = True
            self._last_geometry = self._window_geometry()
            self._track_geometry = not self._first_run

    @staticmethod
    def _select_font_family(combo, family):
        index = combo.findText(family)
        if index == -1:
            # Preserve preferences when a saved font or preset is unavailable.
            combo.addItem(family)
            index = combo.count() - 1
        combo.setCurrentIndex(index)

    def _create_font_combo(self, family):
        combo = QComboBox()
        if self._font_families is not None:
            combo.addItems(self._font_families)
        self._select_font_family(combo, family)
        return combo

    def hideEvent(self, event):
        self._save_window_geometry()
        # A deliberate close/hide discards pending changes. Minimize is not exit.
        if not event.spontaneous() and not self._reload_draft:
            self._discard_draft()
        super().hideEvent(event)

    def closeEvent(self, event):
        if not self._reload_draft:
            self._discard_draft()
        super().closeEvent(event)

    def open_glossary(self):
        """Navigate to the source glossary and invoke its Open button."""
        if self.isMinimized():
            self.showNormal()
        else:
            self.show()
        self.raise_()
        self.activateWindow()
        # Showing may initialize or rebuild the tabs after a previous close.
        self._tabs.setCurrentWidget(self._translation_tab)
        QTimer.singleShot(0, self._open_glossary_from_tab)

    def _open_glossary_from_tab(self):
        if not self.isVisible() or not self._tabs.isEnabled():
            return
        local = self._local_translation
        self._translation_tab.ensureWidgetVisible(local._glossary_section)
        if local._glossary_open.isEnabled():
            local._glossary_open.click()
        else:
            local._glossary_edit.setFocus()

    def _initial_window_geometry(self):
        saved = self.settings_service.select("panel_x", "panel_y", "panel_h")
        x, y, height = (saved.get(k) for k in ("panel_x", "panel_y", "panel_h"))
        pos = None
        screen = None
        if all(type(v) is int and -(2**31) <= v < 2**31 for v in (x, y)):
            pos = QPoint(x, y)
            screen = QApplication.screenAt(pos)
        if screen is None:
            # A removed monitor must not strand the Settings window off-screen.
            pos = None
            screen = self.screen() or QApplication.primaryScreen()
        return screen, pos, height

    def _place_window(self, screen, saved_pos):
        if screen is None:
            return
        available = screen.availableGeometry()
        frame = self.frameGeometry()
        max_x = max(available.left(), available.right() - frame.width() + 1)
        if saved_pos is None:
            x = available.left() + (available.width() - frame.width()) // 2
            y = screen.geometry().top()
        else:
            # The saved top-left is on a connected screen; do not shift a
            # deliberately placed window merely because its body extends past it.
            self.move(saved_pos)
            return
        self.move(min(max(x, available.left()), max_x), y)

    def _window_geometry(self):
        return self.pos().x(), self.pos().y(), self.height()

    def _queue_window_geometry(self):
        if not self._track_geometry or not self.isVisible() or self.isMinimized() or self.isMaximized() or self.isFullScreen():
            return
        geometry = self._window_geometry()
        if geometry == self._last_geometry:
            self._pending_geometry = None
            self._geometry_timer.stop()
        else:
            self._pending_geometry = geometry
            self._geometry_timer.start()

    def moveEvent(self, event):
        super().moveEvent(event)
        self._queue_window_geometry()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._queue_window_geometry()

    def _save_window_geometry(self):
        self._geometry_timer.stop()
        if self._first_run:
            self._pending_geometry = None
            return
        geometry = self._pending_geometry
        if geometry is None:
            return
        self._pending_geometry = None
        if self.settings_service.commit_changes(
                dict(zip(("panel_x", "panel_y", "panel_h"), geometry)),
                origin="panel_geometry"):
            self._last_geometry = geometry

    def _fit_initial_width(self, screen):
        """Fit all tabs before first show, using the actual UI font and screen."""
        self.ensurePolished()
        layout = self.layout()
        layout.activate()
        margins = layout.contentsMargins()
        # A tab widget can cap its size hint for scroll-area pages. Include
        # each page's own preferred width (including its vertical scrollbar).
        page_width = max(
            self._tabs.widget(i).sizeHint().width()
            for i in range(self._tabs.count())
        )
        width = max(self.width(), self.sizeHint().width() + 20,
                    page_width + margins.left() + margins.right() + 20)
        if screen is not None:
            width = min(width, max(self.minimumWidth(),
                                   screen.availableGeometry().width() - 32))
        self.resize(width, self.height())

    def _fit_height(self, screen, saved_height):
        """Restore user height, or fit content once when no height is saved."""
        limit = screen.availableGeometry().height() - 60 if screen is not None else available_screen_height(self)
        h = saved_height if type(saved_height) is int and saved_height > 0 else self.sizeHint().height() + 20
        self.resize(self.width(), max(min(h, limit), self.minimumHeight()))

    # ── VAD / ASR Tab ──

    def _create_vad_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        s = self._draft_settings

        asr_group = QGroupBox(t("group_asr_input"))
        asr_layout = QGridLayout(asr_group)
        asr_layout.setColumnStretch(0, 1)
        asr_layout.setColumnMinimumWidth(1, 180)

        self._asr_lang = QComboBox()
        for code, native in SOURCE_LANGUAGES:
            label = t("asr_lang_auto") if code == "auto" else native
            self._asr_lang.addItem(f"{code} - {label}", code)
        lang = s.get("asr_language", self._config["asr"].get("language", DEFAULT_SOURCE_LANGUAGE))
        idx = self._asr_lang.findData(source_language_selection(lang))
        if idx >= 0:
            self._asr_lang.setCurrentIndex(idx)
        asr_layout.addWidget(QLabel(t("label_language_hint")), 0, 0)
        asr_layout.addWidget(self._asr_lang, 0, 1)

        self._audio_device = QComboBox()
        self._audio_device.addItem(t("audio_disabled"))
        self._audio_device.addItem(t("system_default"))
        try:
            from livetranslate.audio.capture import list_output_devices

            for name in list_output_devices():
                self._audio_device.addItem(name)
        except Exception:
            pass
        saved_audio = s.get("audio_device", USER_DEFAULTS["audio_device"])
        if saved_audio == "__disabled__":
            self._audio_device.setCurrentIndex(0)
        elif saved_audio:
            idx = self._audio_device.findText(saved_audio)
            if idx < 0:
                self._audio_device.addItem(saved_audio)
                idx = self._audio_device.count() - 1
            self._audio_device.setCurrentIndex(idx)
        else:
            self._audio_device.setCurrentIndex(1)  # system default
        asr_layout.addWidget(QLabel(t("label_audio")), 1, 0)
        asr_layout.addWidget(self._audio_device, 1, 1)

        self._mic_device = QComboBox()
        self._mic_device.addItem(t("mic_disabled"))
        self._mic_device.addItem(t("system_default"))
        try:
            from livetranslate.audio.capture import list_input_devices

            for name in list_input_devices():
                self._mic_device.addItem(name)
        except Exception:
            pass
        saved_mic = s.get("mic_device", USER_DEFAULTS["mic_device"])
        if saved_mic:
            if saved_mic == "__default__":
                self._mic_device.setCurrentIndex(1)
            else:
                idx = self._mic_device.findText(saved_mic)
                if idx < 0:
                    self._mic_device.addItem(saved_mic)
                    idx = self._mic_device.count() - 1
                self._mic_device.setCurrentIndex(idx)
        asr_layout.addWidget(QLabel(t("label_mic")), 2, 0)
        asr_layout.addWidget(self._mic_device, 2, 1)

        self._ui_lang_combo = QComboBox()
        for code, name in UI_LANGUAGES:
            self._ui_lang_combo.addItem(name, code)
        saved_lang = s.get("ui_lang", get_lang())
        index = self._ui_lang_combo.findData(saved_lang)
        if index < 0:
            index = self._ui_lang_combo.findData(get_lang())
        self._ui_lang_combo.setCurrentIndex(max(0, index))
        asr_layout.addWidget(QLabel(t("label_ui_lang")), 3, 0)
        asr_layout.addWidget(self._ui_lang_combo, 3, 1)

        self._ui_font_combo = self._create_font_combo(s.get("ui_font_family", USER_DEFAULTS["ui_font_family"]))
        font_label = QLabel(t("label_ui_font"))
        font_label.setBuddy(self._ui_font_combo)
        asr_layout.addWidget(font_label, 4, 0)
        asr_layout.addWidget(self._ui_font_combo, 4, 1)

        layout.addWidget(asr_group)

        self._crispasr_group = QGroupBox(t("group_crispasr_local"))
        crispasr_layout = QGridLayout(self._crispasr_group)
        layout.addWidget(self._crispasr_group)

        self._crispasr_local = CrispASRLocalSettings(s.get(CRISPASR_SETTINGS) or {})
        self._crispasr_local.confirmation_checked.connect(self._crispasr_confirmation_checked)
        self._crispasr_local.confirmation_problem.connect(
            lambda light: self._show_confirmation_problem(0, light))
        self._apply_asr_language_selection()
        crispasr_layout.addWidget(self._crispasr_local, 1, 0, 1, 2)

        layout.addStretch()
        return widget

    # ── Translation Tab ──

    def _create_translation_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        s = self._draft_settings

        backend_row = QHBoxLayout()
        backend_label = QLabel(t("translation_backend"))
        self._translation_backend = QComboBox()
        self._translation_backend.addItem(t("translation_openai"), "openai_compatible")
        self._translation_backend.addItem(t("translation_llama_local"), LOCAL_BACKEND)
        backend = self._translation_backend.findData(s.get("translation_backend", USER_DEFAULTS["translation_backend"]))
        self._translation_backend.setCurrentIndex(backend if backend >= 0 else self._translation_backend.findData(LOCAL_BACKEND))
        backend_label.setBuddy(self._translation_backend)
        backend_row.addWidget(backend_label)
        backend_row.addWidget(self._translation_backend, 1)
        layout.addLayout(backend_row)

        models_group = QGroupBox(t("group_model_configs"))
        models_layout = QVBoxLayout(models_group)

        self._model_list = QListWidget()
        self._model_list.setFont(QFont("Consolas", 9))
        self._model_list.itemDoubleClicked.connect(self._on_model_double_clicked)
        self._refresh_model_list()
        models_layout.addWidget(self._model_list)

        btn_row = QHBoxLayout()
        add_btn = QPushButton(t("btn_add"))
        add_btn.clicked.connect(self._add_model)
        btn_row.addWidget(add_btn)
        edit_btn = QPushButton(t("btn_edit"))
        edit_btn.clicked.connect(self._edit_model)
        btn_row.addWidget(edit_btn)
        dup_btn = QPushButton(t("btn_duplicate"))
        dup_btn.clicked.connect(self._dup_model)
        btn_row.addWidget(dup_btn)
        del_btn = QPushButton(t("btn_remove"))
        del_btn.clicked.connect(self._remove_model)
        btn_row.addWidget(del_btn)
        models_layout.addLayout(btn_row)
        layout.addWidget(models_group)

        self._local_translation = LocalTranslationSettings(s.get(LOCAL_BACKEND) or {})
        self._local_translation.confirmation_checked.connect(self._local_confirmation_checked)
        self._local_translation.confirmation_problem.connect(
            lambda light: self._show_confirmation_problem(1, light))
        self._local_translation.glossary_update_requested.connect(self._update_glossary)
        # Keep the glossary accessible without switching translation backends.
        glossary_section = self._local_translation._glossary_section
        self._local_translation.layout().removeWidget(glossary_section)
        layout.addWidget(glossary_section)
        layout.addWidget(self._local_translation)
        self._asr_lang.currentIndexChanged.connect(self._update_flusher_languages)
        self._crispasr_local.asr_model_changed.connect(self._on_asr_model_changed)
        self._update_flusher_languages()

        self._prompt_group = QGroupBox()
        prompt_layout = QVBoxLayout(self._prompt_group)
        self._prompt_preset_row = QWidget()
        preset_row = QHBoxLayout(self._prompt_preset_row)
        preset_row.setContentsMargins(0, 0, 0, 0)
        preset_row.addWidget(QLabel(t("label_prompt_preset")))
        self._prompt_preset = QComboBox()
        for key in ("default", "esports", "anime", "webid", "custom"):
            self._prompt_preset.addItem(t(f"prompt_{key}"), key)
        self._prompt_preset.currentIndexChanged.connect(self._on_prompt_preset_changed)
        preset_row.addWidget(self._prompt_preset, 1)
        prompt_layout.addWidget(self._prompt_preset_row)
        self._plamo_prompt_hint = QLabel(t("plamo_prompt_hint"))
        self._plamo_prompt_hint.setWordWrap(True)
        prompt_layout.addWidget(self._plamo_prompt_hint)
        self._prompt_edit = QTextEdit()
        self._prompt_edit.setFont(QFont("Consolas", 9))
        self._prompt_edit.setMaximumHeight(100)
        prompt_layout.addWidget(self._prompt_edit)
        restore = QPushButton(t("btn_restore_default"))
        restore.clicked.connect(self._restore_prompt_default)
        prompt_layout.addWidget(restore)
        self._prompt_profile = None
        self._prompt_edit.textChanged.connect(self._on_prompt_text_changed)
        layout.addWidget(self._prompt_group)

        def show_translation_backend():
            local = self._translation_backend.currentData() == LOCAL_BACKEND
            models_group.setVisible(not local)
            self._local_translation.setVisible(local)
            self._show_prompt_profile()

        self._translation_backend.currentIndexChanged.connect(show_translation_backend)
        self._local_translation.model_changed.connect(self._show_prompt_profile)
        show_translation_backend()

        net_group = QGroupBox(t("group_network"))
        net_layout = QGridLayout(net_group)
        net_layout.setColumnStretch(0, 1)
        net_layout.setColumnMinimumWidth(1, 180)
        net_layout.addWidget(QLabel(t("label_timeout")), 0, 0)
        self._timeout_spin = QSpinBox()
        self._timeout_spin.setRange(1, 60)
        self._timeout_spin.setValue(s.get("timeout", USER_DEFAULTS["timeout"]))
        self._timeout_spin.setSuffix(" s")
        self._timeout_spin.valueChanged.connect(
            lambda v: self._draft_settings.update({"timeout": v})
        )
        net_layout.addWidget(self._timeout_spin, 0, 1)
        layout.addWidget(net_group)

        layout.addStretch()
        return widget

    # ── Style Tab ──

    def _create_style_tab(self):
        from livetranslate.ui.style import DEFAULT_STYLE

        widget = QWidget()
        layout = QVBoxLayout(widget)
        s = self._draft_settings.get("style", dict(DEFAULT_STYLE))

        # Preset group
        preset_group = QGroupBox(t("group_preset"))
        preset_layout = QHBoxLayout(preset_group)
        self._style_preset = QComboBox()
        preset_names = [
            ("default", t("preset_default")),
            ("transparent", t("preset_transparent")),
            ("compact", t("preset_compact")),
            ("light", t("preset_light")),
            ("dracula", t("preset_dracula")),
            ("nord", t("preset_nord")),
            ("monokai", t("preset_monokai")),
            ("solarized", t("preset_solarized")),
            ("gruvbox", t("preset_gruvbox")),
            ("tokyo_night", t("preset_tokyo_night")),
            ("catppuccin", t("preset_catppuccin")),
            ("one_dark", t("preset_one_dark")),
            ("everforest", t("preset_everforest")),
            ("kanagawa", t("preset_kanagawa")),
            ("custom", t("preset_custom")),
        ]
        self._preset_keys = [k for k, _ in preset_names]
        for _, label in preset_names:
            self._style_preset.addItem(label)
        current_preset = s.get("preset", DEFAULT_STYLE["preset"])
        if current_preset in self._preset_keys:
            self._style_preset.setCurrentIndex(self._preset_keys.index(current_preset))
        else:
            self._style_preset.setCurrentIndex(5)  # custom
        self._style_preset.currentIndexChanged.connect(self._on_preset_changed)
        preset_layout.addWidget(self._style_preset, 1)
        reset_btn = QPushButton(t("btn_reset_style"))
        reset_btn.clicked.connect(self._reset_style)
        preset_layout.addWidget(reset_btn)
        reset_pos_btn = QPushButton(t("btn_reset_positions"))
        reset_pos_btn.clicked.connect(self._stage_reset_positions)
        preset_layout.addWidget(reset_pos_btn)
        layout.addWidget(preset_group)

        # Background group
        bg_group = QGroupBox(t("group_background"))
        bg_layout = QGridLayout(bg_group)
        bg_layout.setColumnStretch(0, 1)
        bg_layout.setColumnMinimumWidth(1, 180)

        bg_layout.addWidget(QLabel(t("label_bg_color")), 0, 0)
        self._bg_color_btn = self._make_color_btn(
            s.get("bg_color", DEFAULT_STYLE["bg_color"])
        )
        self._bg_color_btn.clicked.connect(lambda: self._pick_color(self._bg_color_btn))
        bg_layout.addWidget(self._bg_color_btn, 0, 1)

        bg_layout.addWidget(QLabel(t("label_bg_opacity")), 1, 0)
        self._bg_opacity = QSpinBox()
        self._bg_opacity.setRange(0, 100)
        self._bg_opacity.setSuffix("%")
        self._bg_opacity.setValue(round(s.get("bg_opacity", DEFAULT_STYLE["bg_opacity"]) / 255 * 100))
        self._bg_opacity.valueChanged.connect(self._on_style_value_changed)
        bg_layout.addWidget(self._bg_opacity, 1, 1)

        bg_layout.addWidget(QLabel(t("label_header_color")), 2, 0)
        self._header_color_btn = self._make_color_btn(
            s.get("header_color", DEFAULT_STYLE["header_color"])
        )
        self._header_color_btn.clicked.connect(
            lambda: self._pick_color(self._header_color_btn)
        )
        bg_layout.addWidget(self._header_color_btn, 2, 1)

        bg_layout.addWidget(QLabel(t("label_header_opacity")), 3, 0)
        self._header_opacity = QSpinBox()
        self._header_opacity.setRange(0, 100)
        self._header_opacity.setSuffix("%")
        self._header_opacity.setValue(round(s.get("header_opacity", DEFAULT_STYLE["header_opacity"]) / 255 * 100))
        self._header_opacity.valueChanged.connect(self._on_style_value_changed)
        bg_layout.addWidget(self._header_opacity, 3, 1)

        bg_layout.addWidget(QLabel(t("label_border_radius")), 4, 0)
        self._border_radius = QSpinBox()
        self._border_radius.setRange(0, 30)
        self._border_radius.setValue(
            s.get("border_radius", DEFAULT_STYLE["border_radius"])
        )
        self._border_radius.setSuffix(" px")
        self._border_radius.valueChanged.connect(self._on_style_value_changed)
        bg_layout.addWidget(self._border_radius, 4, 1)

        layout.addWidget(bg_group)

        # Text group
        text_group = QGroupBox(t("group_text"))
        text_layout = QGridLayout(text_group)
        text_layout.setColumnStretch(0, 1)
        text_layout.setColumnMinimumWidth(1, 180)

        text_layout.addWidget(QLabel(t("label_original_font")), 0, 0)
        self._orig_font_combo = self._create_font_combo(
            s.get("original_font_family", DEFAULT_STYLE["original_font_family"])
        )
        self._orig_font_combo.currentTextChanged.connect(self._on_style_value_changed)
        text_layout.addWidget(self._orig_font_combo, 0, 1)

        text_layout.addWidget(QLabel(t("label_original_font_size")), 1, 0)
        self._orig_font_size = QSpinBox()
        self._orig_font_size.setRange(6, 24)
        self._orig_font_size.setValue(
            s.get("original_font_size", DEFAULT_STYLE["original_font_size"])
        )
        self._orig_font_size.setSuffix(" pt")
        self._orig_font_size.valueChanged.connect(self._on_style_value_changed)
        text_layout.addWidget(self._orig_font_size, 1, 1)

        text_layout.addWidget(QLabel(t("label_original_color")), 2, 0)
        self._orig_color_btn = self._make_color_btn(
            s.get("original_color", DEFAULT_STYLE["original_color"])
        )
        self._orig_color_btn.clicked.connect(
            lambda: self._pick_color(self._orig_color_btn)
        )
        text_layout.addWidget(self._orig_color_btn, 2, 1)

        text_layout.addWidget(QLabel(t("label_translation_font")), 3, 0)
        self._trans_font_combo = self._create_font_combo(
            s.get("translation_font_family", DEFAULT_STYLE["translation_font_family"])
        )
        self._trans_font_combo.currentTextChanged.connect(self._on_style_value_changed)
        text_layout.addWidget(self._trans_font_combo, 3, 1)

        text_layout.addWidget(QLabel(t("label_translation_font_size")), 4, 0)
        self._trans_font_size = QSpinBox()
        self._trans_font_size.setRange(6, 24)
        self._trans_font_size.setValue(
            s.get("translation_font_size", DEFAULT_STYLE["translation_font_size"])
        )
        self._trans_font_size.setSuffix(" pt")
        self._trans_font_size.valueChanged.connect(self._on_style_value_changed)
        text_layout.addWidget(self._trans_font_size, 4, 1)

        text_layout.addWidget(QLabel(t("label_translation_color")), 5, 0)
        self._trans_color_btn = self._make_color_btn(
            s.get("translation_color", DEFAULT_STYLE["translation_color"])
        )
        self._trans_color_btn.clicked.connect(
            lambda: self._pick_color(self._trans_color_btn)
        )
        text_layout.addWidget(self._trans_color_btn, 5, 1)

        text_layout.addWidget(QLabel(t("label_timestamp_color")), 6, 0)
        self._ts_color_btn = self._make_color_btn(
            s.get("timestamp_color", DEFAULT_STYLE["timestamp_color"])
        )
        self._ts_color_btn.clicked.connect(lambda: self._pick_color(self._ts_color_btn))
        text_layout.addWidget(self._ts_color_btn, 6, 1)

        layout.addWidget(text_group)

        # Window group
        win_group = QGroupBox(t("group_window"))
        win_layout = QGridLayout(win_group)
        win_layout.setColumnStretch(0, 1)
        win_layout.setColumnMinimumWidth(1, 180)
        win_layout.addWidget(QLabel(t("label_window_opacity")), 0, 0)
        self._window_opacity = QSpinBox()
        self._window_opacity.setRange(30, 100)
        self._window_opacity.setSuffix("%")
        self._window_opacity.setValue(s.get("window_opacity", DEFAULT_STYLE["window_opacity"]))
        self._window_opacity.valueChanged.connect(self._on_style_value_changed)
        win_layout.addWidget(self._window_opacity, 0, 1)
        layout.addWidget(win_group)

        layout.addStretch()
        return widget

    def _make_color_btn(self, color: str) -> QPushButton:
        btn = QPushButton()
        btn.setFixedSize(60, 24)
        btn.setProperty("hex_color", color)
        btn.setStyleSheet(
            f"background-color: {color}; border: 1px solid #888; border-radius: 3px;"
        )
        return btn

    def _pick_color(self, btn: QPushButton):
        from PyQt6.QtGui import QColor as _QColor

        current = _QColor(btn.property("hex_color"))
        color = QColorDialog.getColor(current, self)
        if color.isValid():
            hex_c = color.name()
            btn.setProperty("hex_color", hex_c)
            btn.setStyleSheet(
                f"background-color: {hex_c}; border: 1px solid #888; border-radius: 3px;"
            )
            self._on_style_value_changed()

    def _collect_style(self) -> dict:
        return {
            "preset": self._preset_keys[self._style_preset.currentIndex()],
            "bg_color": self._bg_color_btn.property("hex_color"),
            "bg_opacity": round(self._bg_opacity.value() / 100 * 255),
            "header_color": self._header_color_btn.property("hex_color"),
            "header_opacity": round(self._header_opacity.value() / 100 * 255),
            "border_radius": self._border_radius.value(),
            "original_font_family": self._orig_font_combo.currentText(),
            "translation_font_family": self._trans_font_combo.currentText(),
            "original_font_size": self._orig_font_size.value(),
            "translation_font_size": self._trans_font_size.value(),
            "original_color": self._orig_color_btn.property("hex_color"),
            "translation_color": self._trans_color_btn.property("hex_color"),
            "timestamp_color": self._ts_color_btn.property("hex_color"),
            "window_opacity": self._window_opacity.value(),
        }

    def _apply_style_to_controls(self, s: dict):
        """Update all style controls to match a style dict, without triggering auto-save."""
        self._bg_color_btn.setProperty("hex_color", s["bg_color"])
        self._bg_color_btn.setStyleSheet(
            f"background-color: {s['bg_color']}; border: 1px solid #888; border-radius: 3px;"
        )
        self._bg_opacity.setValue(round(s["bg_opacity"] / 255 * 100))
        self._header_color_btn.setProperty("hex_color", s["header_color"])
        self._header_color_btn.setStyleSheet(
            f"background-color: {s['header_color']}; border: 1px solid #888; border-radius: 3px;"
        )
        self._header_opacity.setValue(round(s["header_opacity"] / 255 * 100))
        self._border_radius.setValue(s["border_radius"])
        self._select_font_family(self._orig_font_combo, s["original_font_family"])
        self._select_font_family(self._trans_font_combo, s["translation_font_family"])
        self._orig_font_size.setValue(s["original_font_size"])
        self._trans_font_size.setValue(s["translation_font_size"])
        self._orig_color_btn.setProperty("hex_color", s["original_color"])
        self._orig_color_btn.setStyleSheet(
            f"background-color: {s['original_color']}; border: 1px solid #888; border-radius: 3px;"
        )
        self._trans_color_btn.setProperty("hex_color", s["translation_color"])
        self._trans_color_btn.setStyleSheet(
            f"background-color: {s['translation_color']}; border: 1px solid #888; border-radius: 3px;"
        )
        self._ts_color_btn.setProperty("hex_color", s["timestamp_color"])
        self._ts_color_btn.setStyleSheet(
            f"background-color: {s['timestamp_color']}; border: 1px solid #888; border-radius: 3px;"
        )
        self._window_opacity.setValue(s["window_opacity"])

    def _on_preset_changed(self, index):
        from livetranslate.ui.style import STYLE_PRESETS

        key = self._preset_keys[index]
        if key == "custom":
            return
        preset = STYLE_PRESETS.get(key)
        if not preset:
            return
        self._block_style_signals(True)
        self._apply_style_to_controls(preset)
        self._block_style_signals(False)

    def _on_style_value_changed(self, *_args):
        """When any style control changes manually, switch preset to Custom."""
        custom_idx = len(self._preset_keys) - 1
        if self._style_preset.currentIndex() != custom_idx:
            self._style_preset.blockSignals(True)
            self._style_preset.setCurrentIndex(custom_idx)
            self._style_preset.blockSignals(False)

    def _reset_style(self):
        from livetranslate.ui.style import DEFAULT_STYLE

        self._style_preset.blockSignals(True)
        self._style_preset.setCurrentIndex(0)  # default
        self._style_preset.blockSignals(False)
        self._block_style_signals(True)
        self._apply_style_to_controls(DEFAULT_STYLE)
        self._block_style_signals(False)

    def _block_style_signals(self, block: bool):
        for w in (
            self._bg_opacity,
            self._header_opacity,
            self._border_radius,
            self._orig_font_combo,
            self._trans_font_combo,
            self._orig_font_size,
            self._trans_font_size,
            self._window_opacity,
        ):
            w.blockSignals(block)

    # ── Subtitle Tab ──

    def _create_subtitle_tab(self):
        subtitle_settings = _merge_settings(
            DEFAULT_SUBTITLE_WIN_SETTINGS, self._draft_settings.get("subtitle_mode"),
        )
        self._draft_settings["subtitle_mode"] = subtitle_settings
        self._subtitle_widget = SubtitleSettingsWidget(
            subtitle_settings, model_provider=self.get_draft_active_model,
            target_language=self._draft_settings["target_language"],
        )
        self._subtitle_widget.set_periodic_asr(self._crispasr_local.periodic_asr_enabled())
        self._crispasr_local.periodic_asr_changed.connect(self._subtitle_widget.set_periodic_asr)
        self._subtitle_widget.settings_changed.connect(self._on_subtitle_settings_changed)
        return self._subtitle_widget

    def _on_subtitle_settings_changed(self, s):
        self._draft_settings["subtitle_mode"] = deepcopy(s)

    def _update_flusher_languages(self):
        self._local_translation.set_flusher_languages(
            self._get_asr_lang_code(),
            self._draft_settings["target_language"],
        )

    def update_subtitle_target_language(self, lang):
        # Explicit Overlay/tray actions are already committed and may update
        # their matching draft field without publishing other pending changes.
        self._draft_settings["target_language"] = lang
        self._draft_baseline["target_language"] = lang
        if not self._reload_draft:
            self._subtitle_widget.set_target_language(lang)
            self._update_flusher_languages()

    def _apply_asr_language_selection(self, code=None):
        model = self._crispasr_local.selected_asr_model()
        selected = source_language_selection(
            self._asr_lang.currentData() if code is None else code, model)
        blocked = self._asr_lang.blockSignals(True)
        self._asr_lang.setCurrentIndex(self._asr_lang.findData(selected))
        self._asr_lang.setEnabled(len(source_languages_for_model(model)) > 1)
        self._asr_lang.blockSignals(blocked)

    def _on_asr_model_changed(self, _model):
        self._apply_asr_language_selection()
        self._update_flusher_languages()

    def sync_external_asr_language(self, code):
        self._draft_settings["asr_language"] = code
        self._draft_baseline["asr_language"] = code
        if not self._reload_draft:
            self._apply_asr_language_selection(code)
            self._update_flusher_languages()

    def sync_external_subtitle_click_through(self, checked):
        self._draft_settings.setdefault("subtitle_mode", {})["click_through"] = checked
        self._draft_baseline.setdefault("subtitle_mode", {})["click_through"] = checked
        if not self._reload_draft:
            w = self._subtitle_widget
            w._click_through_check.blockSignals(True)
            w._click_through_check.setChecked(checked)
            w._click_through_check.blockSignals(False)
            w._settings["click_through"] = checked

    def sync_external_active_model(self, index):
        if self._draft_settings.get("models") == self._draft_baseline.get("models"):
            self._draft_settings["active_model"] = index
            self._draft_baseline["active_model"] = index
            if not self._reload_draft:
                self._refresh_model_list()

    # ── Benchmark Tab ──

    def _create_benchmark_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        ctrl_row = QHBoxLayout()
        ctrl_row.addWidget(QLabel(t("label_source")))
        self._bench_lang = QComboBox()
        self._bench_lang.addItems(["ja", "en", "zh", "ko", "fr", "de"])
        self._bench_lang.setCurrentIndex(0)
        ctrl_row.addWidget(self._bench_lang)
        ctrl_row.addWidget(QLabel(t("target_label")))
        self._bench_target = QComboBox()
        self._bench_target.addItems([code for code, _ in TARGET_LANGUAGES])
        ctrl_row.addWidget(self._bench_target)
        ctrl_row.addStretch()
        self._bench_btn = QPushButton(t("btn_test_all"))
        self._bench_btn.clicked.connect(self._run_benchmark)
        ctrl_row.addWidget(self._bench_btn)
        layout.addLayout(ctrl_row)

        self._bench_output = QTextEdit()
        self._bench_output.setReadOnly(True)
        self._bench_output.setFont(QFont("Consolas", 9))
        self._bench_output.setStyleSheet(
            "background: #1e1e2e; color: #cdd6f4; border: 1px solid #444;"
        )
        layout.addWidget(self._bench_output)

        return widget

    # ── Cache Tab ──

    def _create_changelog_tab(self):
        from livetranslate.ui.dialogs import _load_latest_changelog
        widget = QWidget()
        layout = QVBoxLayout(widget)
        _, html = _load_latest_changelog()
        from PyQt6.QtWidgets import QTextBrowser
        browser = QTextBrowser()
        browser.setOpenExternalLinks(True)
        browser.setHtml(html)
        browser.setFont(QFont("Microsoft YaHei UI", 10))
        layout.addWidget(browser)
        return widget

    def _create_transcript_tab(self):
        from PyQt6.QtWidgets import QCheckBox

        widget = QWidget()
        layout = QVBoxLayout(widget)
        s = self._draft_settings

        # Transcript auto-save group
        ts_group = QGroupBox(t("group_transcript"))
        ts_layout = QHBoxLayout(ts_group)
        self._auto_save_transcript_cb = QCheckBox(t("label_auto_save_transcript"))
        self._auto_save_transcript_cb.setToolTip(t("auto_save_transcript_tooltip"))
        self._auto_save_transcript_cb.setChecked(s.get("auto_save_transcript", USER_DEFAULTS["auto_save_transcript"]))
        ts_layout.addWidget(self._auto_save_transcript_cb, 1)
        ts_open_btn = QPushButton(t("btn_open_transcripts"))
        ts_open_btn.clicked.connect(self._open_transcripts_folder)
        ts_layout.addWidget(ts_open_btn)
        layout.addWidget(ts_group)

        self._save_asr_audio_cb = QCheckBox(t("label_save_asr_audio"))
        self._save_asr_audio_cb.setToolTip(t("save_asr_audio_tooltip"))
        self._save_asr_audio_cb.setChecked(s.get("save_asr_audio", USER_DEFAULTS["save_asr_audio"]) is True)
        layout.addWidget(self._save_asr_audio_cb)

        layout.addStretch()
        return widget

    def _open_transcripts_folder(self):
        ts_dir = TRANSCRIPT_DIR
        ts_dir.mkdir(parents=True, exist_ok=True)
        os.startfile(str(ts_dir))

    def _get_asr_lang_code(self) -> str:
        """Get the language code from the ASR language combo (stored as userData)."""
        return source_language_selection(self._asr_lang.currentData(), self._crispasr_local.selected_asr_model())

    def _refresh_model_list(self):
        self._model_list.clear()
        active = self._draft_settings.get("active_model", USER_DEFAULTS["active_model"])
        for i, m in enumerate(self._draft_settings.get("models", [])):
            prefix = ">>> " if i == active else "    "
            proxy = m.get("proxy", API_MODEL_DEFAULTS["proxy"])
            proxy_tag = f"  [proxy: {proxy}]" if proxy != "none" else ""
            text = (
                f"{prefix}{m['name']}{proxy_tag}\n     {m['api_base']}  |  {m['model']}"
            )
            item = QListWidgetItem(text)
            if i == active:
                font = item.font()
                font.setBold(True)
                item.setFont(font)
            self._model_list.addItem(item)

    def _add_model(self):
        dlg = ModelEditDialog(self)
        if dlg.exec():
            data = dlg.get_data()
            if data["name"] and data["model"]:
                self._draft_settings.setdefault("models", []).append(data)
                self._refresh_model_list()

    def _edit_model(self):
        row = self._model_list.currentRow()
        models = self._draft_settings.get("models", [])
        if row < 0 or row >= len(models):
            return
        dlg = ModelEditDialog(self, models[row])
        if dlg.exec():
            data = dlg.get_data()
            if data["name"] and data["model"]:
                models[row] = data
                self._refresh_model_list()

    def _dup_model(self):
        row = self._model_list.currentRow()
        models = self._draft_settings.get("models", [])
        if row < 0 or row >= len(models):
            return
        dup = deepcopy(models[row])
        dup["name"] = dup["name"] + " (copy)"
        models.append(dup)
        self._refresh_model_list()

    def _remove_model(self):
        row = self._model_list.currentRow()
        models = self._draft_settings.get("models", [])
        if row < 0 or row >= len(models) or len(models) <= 1:
            return
        models.pop(row)
        active = self._draft_settings.get("active_model", USER_DEFAULTS["active_model"])
        if row < active:
            self._draft_settings["active_model"] = active - 1
        elif active >= len(models):
            self._draft_settings["active_model"] = len(models) - 1
        self._refresh_model_list()
        self._model_list.setCurrentRow(min(row, len(models) - 1))

    def _on_model_double_clicked(self, item):
        row = self._model_list.row(item)
        models = self._draft_settings.get("models", [])
        if 0 <= row < len(models):
            self._model_list.setCurrentRow(row)
            self._edit_model()

    def _run_benchmark(self):
        models = self._draft_settings.get("models", [])
        if not models:
            return

        source_lang = self._bench_lang.currentText()
        target_lang = self._bench_target.currentText()
        timeout_s = self._draft_settings.get("timeout", USER_DEFAULTS["timeout"])

        self._bench_btn.setEnabled(False)
        self._bench_btn.setText(t("testing"))
        self._bench_output.clear()

        prompt = self._draft_settings["translation_prompts"][OPENAI_PROFILE]
        try:
            prompt = format_translation_prompt(prompt, source_lang, target_lang)
        except (KeyError, IndexError, ValueError) as e:
            log.warning(f"Bad benchmark prompt template, falling back to profile default: {e}")
            prompt = format_translation_prompt(PROMPT_DEFAULTS[OPENAI_PROFILE], source_lang, target_lang)

        run_benchmark(
            models, source_lang, target_lang, timeout_s, prompt, self._bench_result.emit
        )

    def _on_bench_result(self, text: str):
        if text == "__DONE__":
            self._bench_btn.setEnabled(True)
            self._bench_btn.setText(t("btn_test_all"))
        else:
            self._bench_output.append(text)

    # ── Shared logic ──

    def _stage_reset_positions(self):
        self._reset_positions_pending = True
        SilentMessageBox.information(self, self.windowTitle(), "Window positions will reset on Confirm.")

    def switch_model_from_quick_controls(self, kind, model):
        """Switch from either quick-access UI without confirming unrelated edits."""
        if self._confirmation_pending:
            return
        current = self.settings_service
        backend = current.get("translation_backend")
        if kind == "asr":
            if model not in ASR_MODELS or model == current.get(CRISPASR_SETTINGS)["asr_model"]:
                return
        elif kind == LOCAL_BACKEND:
            if model not in MODEL_ASSETS or (backend == kind and model == current.get(kind)["model"]):
                return
        elif kind == OPENAI_PROFILE:
            if (type(model) is not int or not 0 <= model < len(current.get("models", []))
                    or (backend == kind and model == current.get("active_model"))):
                return
        else:
            return

        # API-to-API switches are hot updates and do not depend on native
        # runtime validation. Keep unrelated Settings drafts intact.
        if kind == backend == OPENAI_PROFILE:
            if not current.commit_changes({"active_model": model}):
                SilentMessageBox.warning(self, self.windowTitle(), t("settings_save_failed"))
            return

        # Never silently Confirm an unrelated, unsaved Settings draft.
        if self.isVisible() and not self._reload_draft:
            self._collect_draft_settings()
            if (self._draft_settings != self._draft_baseline
                    or self._reset_positions_pending or self._glossary_update_pending):
                buttons = SilentMessageBox.StandardButton
                answer = SilentMessageBox.question(
                    self, self.windowTitle(), t("tray_discard_draft"),
                    buttons.Yes | buttons.No, buttons.No)
                if answer != buttons.Yes:
                    return
        self._discard_draft()
        self._reload_settings_controls()
        if kind == "asr":
            self._crispasr_local._asr_combo.setCurrentText(model)
        else:
            self._translation_backend.setCurrentIndex(self._translation_backend.findData(kind))
            if kind == LOCAL_BACKEND:
                self._local_translation._model_combo.setCurrentText(model)
            else:
                self._draft_settings["active_model"] = model
                self._refresh_model_list()
        self._confirm_settings()

    def _show_confirmation_problem(self, tab_index, light):
        """Reveal the exact failing runtime/model before the existing download prompt."""
        if not self._confirmation_pending:
            return
        self._tabs.setCurrentIndex(tab_index)
        if self.isMinimized():
            self.showNormal()
        else:
            self.show()
        self.raise_()
        self.activateWindow()
        self._tabs.widget(tab_index).ensureWidgetVisible(light)

    def _confirm_settings(self):
        if self._confirmation_pending:
            return
        self._confirmation_pending = True
        self._confirm_button.setEnabled(False)
        self._tabs.setEnabled(False)
        self._crispasr_local.check_for_confirmation()

    def _crispasr_confirmation_checked(self, ready):
        if not self._confirmation_pending:
            return
        if ready and self._translation_backend.currentData() == LOCAL_BACKEND:
            self._local_translation.check_for_confirmation()
            return
        self._confirmation_pending = False
        self._confirm_button.setEnabled(True)
        self._tabs.setEnabled(True)
        if ready:
            self._commit_confirmed_settings()

    def _local_confirmation_checked(self, ready):
        if not self._confirmation_pending:
            return
        self._confirmation_pending = False
        self._confirm_button.setEnabled(True)
        self._tabs.setEnabled(True)
        if ready and self._translation_backend.currentData() == LOCAL_BACKEND:
            self._commit_confirmed_settings()

    def _update_glossary(self, path):
        """Stage a forced glossary refresh, including when the path is unchanged."""
        self._glossary_update_pending = True
        SilentMessageBox.information(self, "Glossary update", "Glossary will be updated on Confirm.")

    def _commit_confirmed_settings(self):
        # Preserve geometry before Confirm can request a managed restart.
        self._save_window_geometry()
        self._collect_draft_settings()
        extra = (self.reset_positions_provider() if self._reset_positions_pending
                 and self.reset_positions_provider else None)
        result = self.settings_service.commit_changes(
            self._draft_settings, baseline=None if self._first_run else self._draft_baseline,
            origin="setup" if self._first_run else "panel",
            prepare_glossary=True, force_glossary=self._glossary_update_pending,
            extra_changes=extra, force_write=self._first_run,
        )
        if not result:
            SilentMessageBox.warning(self, self.windowTitle(), t("settings_save_failed"))
            return
        self._draft_baseline = deepcopy(self._draft_settings)
        self._glossary_update_pending = False
        self._reset_positions_pending = False
        if self._first_run:
            self.setup_confirmed.emit()
            return
        if not result.restart_required:
            if self.isVisible():
                self.hide()
            else:
                self._discard_draft()

    def _show_glossary_warning(self, error):
        SilentMessageBox.warning(self, "Glossary error",
                                f"{error}\nTranslation will continue without glossary.")

    def _on_service_commit(self, previous, current, origin):
        # An unopened/discarded draft is rebuilt from the latest committed
        # snapshot. Startup/external commits must never instantiate controls.
        if self._tabs is None or self._reload_draft:
            return
        if previous.get("target_language") != current.get("target_language"):
            self.update_subtitle_target_language(current["target_language"])
        if origin == "panel":
            return
        if previous.get("asr_language") != current.get("asr_language"):
            self.sync_external_asr_language(current["asr_language"])
        if previous.get("active_model") != current.get("active_model"):
            self.sync_external_active_model(current["active_model"])
        old_subtitle = previous.get("subtitle_mode") or {}
        new_subtitle = current.get("subtitle_mode") or {}
        if old_subtitle.get("click_through") != new_subtitle.get("click_through"):
            self.sync_external_subtitle_click_through(new_subtitle["click_through"])

    def _show_prompt_profile(self):
        if self._translation_backend.currentData() == LOCAL_BACKEND:
            profile = PLAMO_PROFILE if self._local_translation.selected_model() in PLAMO_MODELS else HYMT_PROFILE
        else:
            profile = OPENAI_PROFILE
        if profile == self._prompt_profile:
            return
        self._prompt_profile = profile
        titles = {OPENAI_PROFILE: "OpenAI Compatible API", PLAMO_PROFILE: "PLaMo 3", HYMT_PROFILE: "Hy-MT3"}
        title_key = {OPENAI_PROFILE: "group_system_prompt", PLAMO_PROFILE: "group_plamo_prompt", HYMT_PROFILE: "group_hymt_prompt"}[profile]
        self._prompt_group.setTitle(f"{titles[profile]} — {t(title_key)}")
        self._prompt_preset_row.setVisible(profile == OPENAI_PROFILE)
        self._plamo_prompt_hint.setVisible(profile == PLAMO_PROFILE)
        self._prompt_edit.blockSignals(True)
        self._prompt_edit.setPlainText(self._draft_settings["translation_prompts"][profile])
        self._prompt_edit.blockSignals(False)
        self._sync_prompt_preset()

    def _sync_prompt_preset(self):
        if self._prompt_profile != OPENAI_PROFILE:
            return
        text = self._prompt_edit.toPlainText().strip()
        key = next((key for key, value in PROMPT_PRESETS.items() if text == value.strip()), "custom")
        self._prompt_preset.blockSignals(True)
        self._prompt_preset.setCurrentIndex(self._prompt_preset.findData(key))
        self._prompt_preset.blockSignals(False)

    def _restore_prompt_default(self):
        self._prompt_edit.setPlainText(PROMPT_DEFAULTS[self._prompt_profile])

    def _on_prompt_preset_changed(self, index):
        if self._prompt_profile != OPENAI_PROFILE:
            return
        key = self._prompt_preset.itemData(index)
        if key in PROMPT_PRESETS:
            self._prompt_edit.setPlainText(PROMPT_PRESETS[key])

    def _on_prompt_text_changed(self):
        profile = self._prompt_profile
        if profile is None:
            return
        # Keep profile edits in the draft even when switching backend/model.
        self._draft_settings["translation_prompts"][profile] = self._prompt_edit.toPlainText()
        self._sync_prompt_preset()

    def _collect_draft_settings(self):
        self._draft_settings["asr_language"] = self._get_asr_lang_code()
        self._draft_settings.pop("crispasr_url", None)
        self._draft_settings.pop("max_speech_duration", None)
        self._draft_settings[CRISPASR_SETTINGS] = {
            **(self._draft_settings.get(CRISPASR_SETTINGS) or {}), **self._crispasr_local.get_settings()
        }
        self._draft_settings[CRISPASR_SETTINGS].pop("port", None)
        audio_idx = self._audio_device.currentIndex()
        if audio_idx == 0:
            self._draft_settings["audio_device"] = "__disabled__"
        elif audio_idx == 1:
            self._draft_settings["audio_device"] = None
        else:
            self._draft_settings["audio_device"] = self._audio_device.currentText()
        mic_idx = self._mic_device.currentIndex()
        if mic_idx == 0:
            self._draft_settings["mic_device"] = None
        elif mic_idx == 1:
            self._draft_settings["mic_device"] = "__default__"
        else:
            self._draft_settings["mic_device"] = self._mic_device.currentText()
        self._draft_settings["timeout"] = self._timeout_spin.value()
        if hasattr(self, "_auto_save_transcript_cb"):
            self._draft_settings["auto_save_transcript"] = (
                self._auto_save_transcript_cb.isChecked()
            )
            self._draft_settings["save_asr_audio"] = self._save_asr_audio_cb.isChecked()
        if hasattr(self, "_style_preset"):
            self._draft_settings["style"] = self._collect_style()
        self._draft_settings["translation_backend"] = self._translation_backend.currentData()
        self._draft_settings["ui_lang"] = self._ui_lang_combo.currentData() or self._startup_ui_lang
        self._draft_settings["ui_font_family"] = self._ui_font_combo.currentText()
        self._draft_settings[LOCAL_BACKEND] = {
            **(self._draft_settings.get(LOCAL_BACKEND) or {}), **self._local_translation.get_settings()
        }
        self._draft_settings[LOCAL_BACKEND].pop("host", None)  # retired legacy setting
        self._subtitle_widget._debounce_timer.stop()
        self._draft_settings["subtitle_mode"] = deepcopy(self._subtitle_widget.get_settings())

    def get_settings(self):
        return self.settings_service.snapshot()

    def get_draft_active_model(self) -> dict | None:
        proposed = {**self._draft_settings, "translation_backend": self._translation_backend.currentData(),
                    LOCAL_BACKEND: self._local_translation.get_settings()}
        return active_model_for(proposed)

