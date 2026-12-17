import json
import logging
import os
import tempfile
from copy import deepcopy
from pathlib import Path

from PyQt6.QtCore import QTimer, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QColorDialog,
    QComboBox,
    QDoubleSpinBox,
    QFontComboBox,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from benchmark import run_benchmark
from dialogs import (
    ModelEditDialog,
    available_screen_height,
    make_scroll_area,
)
from asr_crispasr import DEFAULT_CRISPASR_URL
from i18n import (
    t, SOURCE_LANGUAGES, TARGET_LANGUAGES, UI_LANGUAGES, get_lang,
    source_language_selection, target_language_selection,
)
from subtitle_settings import SubtitleSettingsWidget
from subtitle_window import DEFAULT_SUBTITLE_WIN_SETTINGS, _merge_settings
from llama_config import LOCAL_BACKEND, server_command, local_model_config
from llama_downloads import PLAMO_MODELS
from translator import (OPENAI_PROFILE, PLAMO_PROFILE, HYMT_PROFILE,
                        PROMPT_DEFAULTS, PROMPT_PRESETS, translation_prompts, translation_extra_body)
from translation_local_settings import LocalTranslationSettings
from plamo_bridge import GLOSSARY_JSON_PATH, prepare_glossary_settings

log = logging.getLogger("LiveTranslate.Panel")

SETTINGS_FILE = Path(__file__).parent / "user_settings.json"


def _load_saved_settings() -> dict | None:
    try:
        if SETTINGS_FILE.exists():
            data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8-sig"))
            if not isinstance(data, dict):
                raise ValueError("Settings must be a JSON object")
            log.info(f"Loaded saved settings from {SETTINGS_FILE}")
            return data
    except Exception as e:
        log.warning(f"Failed to load settings: {e}")
    return None


def _save_settings(settings: dict) -> bool:
    try:
        tmp = SETTINGS_FILE.with_suffix(".tmp")
        tmp.write_text(
            json.dumps(settings, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        tmp.replace(SETTINGS_FILE)
        log.info(f"Settings saved to {SETTINGS_FILE}")
        return True
    except Exception as e:
        log.warning(f"Failed to save settings: {e}")
        return False


def _remove_legacy_stream_options(settings):
    """Discard obsolete model output options during settings migration."""
    for model in settings.get("models", []):
        if isinstance(model, dict):
            model.pop("streaming", None)
            if isinstance(model.get("extra_body"), dict):
                body = translation_extra_body(model["extra_body"])
                if body:
                    model["extra_body"] = body
                else:
                    model.pop("extra_body", None)


def _merge_draft_changes(baseline, draft, committed):
    """Merge edited fields only, preserving independent changes made outside Settings."""
    result = deepcopy(committed)
    for key in baseline.keys() - draft.keys():
        result.pop(key, None)
    for key, value in draft.items():
        if key in baseline and value == baseline[key]:
            continue
        if isinstance(value, dict) and isinstance(baseline.get(key), dict) and isinstance(committed.get(key), dict):
            result[key] = _merge_draft_changes(baseline[key], value, committed[key])
        else:
            result[key] = deepcopy(value)
    return result


def _restore_glossary_file(previous):
    """Restore the compiled glossary if committing settings fails."""
    if previous is None:
        GLOSSARY_JSON_PATH.unlink(missing_ok=True)
        return
    if GLOSSARY_JSON_PATH.exists() and GLOSSARY_JSON_PATH.read_bytes() == previous:
        return
    fd, path = tempfile.mkstemp(dir=GLOSSARY_JSON_PATH.parent, prefix="glossary-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(previous)
        os.replace(path, GLOSSARY_JSON_PATH)
    finally:
        if os.path.exists(path):
            os.unlink(path)


class ControlPanel(QWidget):
    """Settings and monitoring panel."""

    settings_changed = pyqtSignal(dict)
    model_changed = pyqtSignal(dict)
    models_list_changed = pyqtSignal(list, int)
    subtitle_settings_changed = pyqtSignal(dict)
    _bench_result = pyqtSignal(str)
    reset_positions = pyqtSignal()
    restart_requested = pyqtSignal()

    def __init__(self, config, saved_settings=None):
        super().__init__()
        self._config = config
        self.setWindowTitle(t("window_control_panel"))
        self.setMinimumSize(480, 420)
        self.resize(520, min(650, available_screen_height(self)))

        self._current_settings = deepcopy(saved_settings if saved_settings is not None else (_load_saved_settings() or {}))
        self._startup_server_command = server_command(self._current_settings)
        self._startup_ui_lang = get_lang()
        self._current_settings["translation_prompts"] = translation_prompts(self._current_settings)
        self._current_settings.pop("system_prompt", None)
        _remove_legacy_stream_options(self._current_settings)

        if "models" not in self._current_settings:
            tc = config["translation"]
            self._current_settings["models"] = [
                {
                    "name": f"{tc['model']}",
                    "api_base": tc["api_base"],
                    "api_key": tc["api_key"],
                    "model": tc["model"],
                    "context_turns": tc.get("context_window", 0),
                }
            ]
            self._current_settings["active_model"] = 0

        self._current_settings["target_language"] = target_language_selection(
            self._current_settings.get("target_language", config["translation"]["target_language"]),
            self.get_active_model(),
        )
        self._confirmation_pending = False
        self._reload_draft = False
        self._reset_positions_pending = False
        self._glossary_update_pending = False
        self._draft_settings = deepcopy(self._current_settings)
        layout = QVBoxLayout(self)
        self._tabs = self._build_tabs()
        layout.addWidget(self._tabs)
        self._collect_draft_settings()
        self._draft_baseline = deepcopy(self._draft_settings)
        self._current_settings = deepcopy(self._draft_settings)

        footer = QHBoxLayout()
        footer.addStretch()
        self._confirm_button = QPushButton(t("settings_confirm"))
        self._confirm_button.clicked.connect(self._confirm_settings)
        footer.addWidget(self._confirm_button)
        layout.addLayout(footer)
        self._bench_result.connect(self._on_bench_result)
        QTimer.singleShot(0, self._fit_height)

    def _build_tabs(self):
        tabs = QTabWidget()
        tabs.addTab(make_scroll_area(self._create_vad_tab()), t("tab_vad_asr"))
        tabs.addTab(
            make_scroll_area(self._create_translation_tab()), t("tab_translation")
        )
        tabs.addTab(make_scroll_area(self._create_style_tab()), t("tab_style"))
        tabs.addTab(make_scroll_area(self._create_subtitle_tab()), t("tab_subtitle"))
        tabs.addTab(self._create_benchmark_tab(), t("tab_benchmark"))
        tabs.addTab(make_scroll_area(self._create_transcript_tab()), t("tab_transcript"))
        tabs.addTab(self._create_changelog_tab(), t("tab_changelog"))

        return tabs

    def _discard_draft(self):
        self._confirmation_pending = False
        self._reset_positions_pending = False
        self._glossary_update_pending = False
        self._local_translation.cancel_confirmation()
        self._subtitle_widget._debounce_timer.stop()
        self._confirm_button.setEnabled(True)
        self._tabs.setEnabled(True)
        self._draft_settings = deepcopy(self._current_settings)
        self._draft_baseline = deepcopy(self._current_settings)
        self._reload_draft = True

    def _reload_settings_controls(self):
        old = self._tabs
        current_tab = old.currentIndex()
        old.hide()
        self._draft_settings = deepcopy(self._current_settings)
        self._tabs = self._build_tabs()
        self.layout().replaceWidget(old, self._tabs)
        old.setParent(None)
        old.deleteLater()
        self._tabs.setCurrentIndex(current_tab)
        self._tabs.show()
        self._collect_draft_settings()
        self._draft_baseline = deepcopy(self._draft_settings)
        self._reload_draft = False

    def showEvent(self, event):
        if self._reload_draft:
            self._reload_settings_controls()
        super().showEvent(event)

    def hideEvent(self, event):
        # A deliberate close/hide discards pending changes. Minimize is not exit.
        if not event.spontaneous() and not self._reload_draft:
            self._discard_draft()
        super().hideEvent(event)

    def closeEvent(self, event):
        if not self._reload_draft:
            self._discard_draft()
        super().closeEvent(event)

    def _fit_height(self):
        """Resize to content height, clamped to the screen (issue #39)."""
        h = min(self.sizeHint().height() + 20, available_screen_height(self))
        self.resize(self.width(), max(h, self.minimumHeight()))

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
        lang = s.get("asr_language", self._config["asr"].get("language", "auto"))
        idx = self._asr_lang.findData(source_language_selection(lang))
        if idx >= 0:
            self._asr_lang.setCurrentIndex(idx)
        asr_layout.addWidget(QLabel(t("label_language_hint")), 0, 0)
        asr_layout.addWidget(self._asr_lang, 0, 1)

        self._audio_device = QComboBox()
        self._audio_device.addItem(t("audio_disabled"))
        self._audio_device.addItem(t("system_default"))
        try:
            from audio_capture import list_output_devices

            for name in list_output_devices():
                self._audio_device.addItem(name)
        except Exception:
            pass
        saved_audio = s.get("audio_device")
        if saved_audio == "__disabled__":
            self._audio_device.setCurrentIndex(0)
        elif saved_audio:
            idx = self._audio_device.findText(saved_audio)
            if idx >= 0:
                self._audio_device.setCurrentIndex(idx)
        else:
            self._audio_device.setCurrentIndex(1)  # system default
        asr_layout.addWidget(QLabel(t("label_audio")), 1, 0)
        asr_layout.addWidget(self._audio_device, 1, 1)

        self._mic_device = QComboBox()
        self._mic_device.addItem(t("mic_disabled"))
        self._mic_device.addItem(t("system_default"))
        try:
            from audio_capture import list_input_devices

            for name in list_input_devices():
                self._mic_device.addItem(name)
        except Exception:
            pass
        saved_mic = s.get("mic_device")
        if saved_mic:
            if saved_mic in ("__default__", "default"):
                self._mic_device.setCurrentIndex(1)
            else:
                idx = self._mic_device.findText(saved_mic)
                if idx >= 0:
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

        layout.addWidget(asr_group)

        self._crispasr_group = QGroupBox(t("group_crispasr_server"))
        crispasr_layout = QGridLayout(self._crispasr_group)
        self._crispasr_default_url = self._config["asr"].get("crispasr_url") or DEFAULT_CRISPASR_URL
        self._crispasr_url_edit = QLineEdit(s.get("crispasr_url") or self._crispasr_default_url)
        self._crispasr_url_edit.setPlaceholderText(self._crispasr_default_url)
        crispasr_layout.addWidget(QLabel(t("crispasr_websocket_url")), 0, 0)
        crispasr_layout.addWidget(self._crispasr_url_edit, 0, 1)
        crispasr_hint = QLabel(t("crispasr_server_hint"))
        crispasr_hint.setWordWrap(True)
        crispasr_layout.addWidget(crispasr_hint, 1, 0, 1, 2)
        layout.addWidget(self._crispasr_group)

        self._max_speech = QDoubleSpinBox()
        self._max_speech.setRange(2.0, 30.0)
        self._max_speech.setSingleStep(1.0)
        self._max_speech.setValue(s.get("max_speech_duration", self._config["asr"]["max_speech_duration"]))
        self._max_speech.setSuffix(" s")
        self._max_speech.setToolTip(t("crispasr_max_speech_hint"))
        crispasr_layout.addWidget(QLabel(t("label_max_speech")), 2, 0)
        crispasr_layout.addWidget(self._max_speech, 2, 1)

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
        backend = self._translation_backend.findData(s.get("translation_backend"))
        self._translation_backend.setCurrentIndex(max(0, backend))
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
        self._local_translation.glossary_update_requested.connect(self._update_glossary)
        layout.addWidget(self._local_translation)

        self._prompt_group = QGroupBox()
        prompt_layout = QVBoxLayout(self._prompt_group)
        self._prompt_preset_row = QWidget()
        preset_row = QHBoxLayout(self._prompt_preset_row)
        preset_row.setContentsMargins(0, 0, 0, 0)
        preset_row.addWidget(QLabel(t("label_prompt_preset")))
        self._prompt_preset = QComboBox()
        for key in ("daily", "esports", "anime", "webid", "custom"):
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
        self._timeout_spin.setValue(s.get("timeout", 5))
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
        from subtitle_overlay import DEFAULT_STYLE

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
        current_preset = s.get("preset", "default")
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
        self._orig_font_combo = QFontComboBox()
        self._orig_font_combo.setCurrentFont(
            QFont(s.get("original_font_family", DEFAULT_STYLE["original_font_family"]))
        )
        self._orig_font_combo.currentFontChanged.connect(self._on_style_value_changed)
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
        self._trans_font_combo = QFontComboBox()
        self._trans_font_combo.setCurrentFont(
            QFont(
                s.get(
                    "translation_font_family", DEFAULT_STYLE["translation_font_family"]
                )
            )
        )
        self._trans_font_combo.currentFontChanged.connect(self._on_style_value_changed)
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
            "original_font_family": self._orig_font_combo.currentFont().family(),
            "translation_font_family": self._trans_font_combo.currentFont().family(),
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
        self._orig_font_combo.setCurrentFont(QFont(s["original_font_family"]))
        self._trans_font_combo.setCurrentFont(QFont(s["translation_font_family"]))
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
        from subtitle_overlay import STYLE_PRESETS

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
        from subtitle_overlay import DEFAULT_STYLE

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
        self._subtitle_widget.settings_changed.connect(self._on_subtitle_settings_changed)
        return self._subtitle_widget

    def _on_subtitle_settings_changed(self, s):
        self._draft_settings["subtitle_mode"] = deepcopy(s)

    def update_subtitle_settings(self, s):
        s = _merge_settings(DEFAULT_SUBTITLE_WIN_SETTINGS, s)
        self._draft_settings["subtitle_mode"] = deepcopy(s)
        if not self._reload_draft:
            self._subtitle_widget.update_settings(s)

    def update_subtitle_target_language(self, lang):
        # Explicit Overlay/tray actions are already committed and may update
        # their matching draft field without publishing other pending changes.
        self._draft_settings["target_language"] = lang
        self._draft_baseline["target_language"] = lang
        if not self._reload_draft:
            self._subtitle_widget.set_target_language(lang)

    def sync_external_asr_language(self, code):
        self._draft_settings["asr_language"] = code
        self._draft_baseline["asr_language"] = code
        if not self._reload_draft:
            idx = self._asr_lang.findData(code)
            if idx >= 0:
                self._asr_lang.blockSignals(True)
                self._asr_lang.setCurrentIndex(idx)
                self._asr_lang.blockSignals(False)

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
        from dialogs import _load_latest_changelog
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
        self._auto_save_transcript_cb.setChecked(s.get("auto_save_transcript", True))
        ts_layout.addWidget(self._auto_save_transcript_cb, 1)
        ts_open_btn = QPushButton(t("btn_open_transcripts"))
        ts_open_btn.clicked.connect(self._open_transcripts_folder)
        ts_layout.addWidget(ts_open_btn)
        layout.addWidget(ts_group)

        layout.addStretch()
        return widget

    def _open_transcripts_folder(self):
        from pathlib import Path
        ts_dir = Path(__file__).parent / "transcripts"
        ts_dir.mkdir(parents=True, exist_ok=True)
        os.startfile(str(ts_dir))

    def _get_asr_lang_code(self) -> str:
        """Get the language code from the ASR language combo (stored as userData)."""
        return self._asr_lang.currentData() or "auto"

    def _refresh_model_list(self):
        self._model_list.clear()
        active = self._draft_settings.get("active_model", 0)
        for i, m in enumerate(self._draft_settings.get("models", [])):
            prefix = ">>> " if i == active else "    "
            proxy = m.get("proxy", "none")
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

    def _emit_models_list_changed(self):
        models = self._current_settings.get("models", [])
        active_idx = self._current_settings.get("active_model", 0)
        if self._current_settings.get("translation_backend") == LOCAL_BACKEND:
            self.models_list_changed.emit([local_model_config(self._current_settings)], 0)
        else:
            self.models_list_changed.emit(models, active_idx)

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
        active = self._draft_settings.get("active_model", 0)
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
        timeout_s = self._draft_settings.get("timeout", 5)

        self._bench_btn.setEnabled(False)
        self._bench_btn.setText(t("testing"))
        self._bench_output.clear()

        from translator import LANGUAGE_DISPLAY

        src = LANGUAGE_DISPLAY.get(source_lang, source_lang)
        tgt = LANGUAGE_DISPLAY.get(target_lang, target_lang)
        prompt = self._draft_settings["translation_prompts"][OPENAI_PROFILE]
        try:
            prompt = prompt.format(source_lang=src, target_lang=tgt)
        except (KeyError, IndexError, ValueError) as e:
            log.warning(f"Bad benchmark prompt template, falling back to profile default: {e}")
            prompt = PROMPT_DEFAULTS[OPENAI_PROFILE].format(source_lang=src, target_lang=tgt)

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
        QMessageBox.information(self, self.windowTitle(), "Window positions will reset on Confirm.")

    def _confirm_settings(self):
        if self._confirmation_pending:
            return
        if self._translation_backend.currentData() == LOCAL_BACKEND:
            self._confirmation_pending = True
            self._confirm_button.setEnabled(False)
            self._tabs.setEnabled(False)
            self._local_translation.check_for_confirmation()
        else:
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
        QMessageBox.information(self, "Glossary update", "Glossary will be updated on Confirm.")

    def _commit_confirmed_settings(self):
        self._collect_draft_settings()
        proposed = _merge_draft_changes(self._draft_baseline, self._draft_settings, self._current_settings)
        # Model-list edits and its selected index form one consistent unit.
        if self._draft_settings.get("models") != self._draft_baseline.get("models"):
            proposed["active_model"] = self._draft_settings.get("active_model", 0)
        active = self._active_model_for(proposed)
        proposed["target_language"] = target_language_selection(
            proposed.get("target_language", self._config["translation"]["target_language"]), active)
        previous_local = self._current_settings.get(LOCAL_BACKEND) or {}
        glossary_path = str(proposed[LOCAL_BACKEND].get("glossary_path") or "").strip()
        compile_glossary = bool(glossary_path) and (
            self._glossary_update_pending
            or previous_local.get("glossary_prepared_path") != glossary_path
            or not all(key in previous_local for key in ("glossary_prepared_path", "glossary_revision", "glossary_enabled"))
        )
        previous_glossary = None
        try:
            if compile_glossary and GLOSSARY_JSON_PATH.exists():
                previous_glossary = GLOSSARY_JSON_PATH.read_bytes()
        except OSError as error:
            log.warning("Unable to snapshot glossary: %s", error)
            QMessageBox.warning(self, self.windowTitle(), t("settings_save_failed"))
            return
        glossary_error = prepare_glossary_settings(
            proposed[LOCAL_BACKEND], previous_local, force=self._glossary_update_pending)
        if glossary_error:
            QMessageBox.warning(self, "Glossary error",
                                f"{glossary_error}\nTranslation will continue without glossary.")
        if not _save_settings(proposed):
            try:
                if compile_glossary:
                    _restore_glossary_file(previous_glossary)
            except OSError as error:
                log.error("Unable to restore glossary after failed settings save: %s", error)
            QMessageBox.warning(self, self.windowTitle(), t("settings_save_failed"))
            return

        previous_model = self.get_active_model()
        previous_prompts = self._current_settings.get("translation_prompts", {})
        self._current_settings = deepcopy(proposed)
        self._draft_baseline = deepcopy(self._draft_settings)
        self._glossary_update_pending = False
        if self._reset_positions_pending:
            self._reset_positions_pending = False
            self.reset_positions.emit()

        if (
            server_command(proposed) != self._startup_server_command
            or proposed["ui_lang"] != self._startup_ui_lang
        ):
            self.restart_requested.emit()
        else:
            self._apply_settings()
            self._emit_models_list_changed()
            active = self.get_active_model()
            if active:
                profile = active.get("prompt_profile", OPENAI_PROFILE)
                if active != previous_model or previous_prompts.get(profile) != proposed["translation_prompts"].get(profile):
                    self.model_changed.emit(active)
            self.hide()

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
        self._draft_settings["crispasr_url"] = (
            self._crispasr_url_edit.text().strip() or self._crispasr_default_url
        )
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
        self._draft_settings["max_speech_duration"] = round(self._max_speech.value(), 2)
        self._draft_settings["timeout"] = self._timeout_spin.value()
        if hasattr(self, "_auto_save_transcript_cb"):
            self._draft_settings["auto_save_transcript"] = (
                self._auto_save_transcript_cb.isChecked()
            )
        if hasattr(self, "_style_preset"):
            self._draft_settings["style"] = self._collect_style()
        self._draft_settings["translation_backend"] = self._translation_backend.currentData()
        self._draft_settings["ui_lang"] = self._ui_lang_combo.currentData() or self._startup_ui_lang
        self._draft_settings[LOCAL_BACKEND] = {
            **(self._draft_settings.get(LOCAL_BACKEND) or {}), **self._local_translation.get_settings()
        }
        self._subtitle_widget._debounce_timer.stop()
        self._draft_settings["subtitle_mode"] = deepcopy(self._subtitle_widget.get_settings())

    def _apply_settings(self):
        """Publish committed settings only, including initial startup."""
        safe = {k: v for k, v in self._current_settings.items()
                if k not in ("models", "system_prompt", "translation_prompts")}
        log.info(f"Settings applied: {safe}")
        self.settings_changed.emit(self.get_settings())
        self.subtitle_settings_changed.emit(deepcopy(self._current_settings["subtitle_mode"]))

    def get_settings(self):
        return deepcopy(self._current_settings)

    @staticmethod
    def _active_model_for(settings):
        if settings.get("translation_backend") == LOCAL_BACKEND:
            return local_model_config(settings)
        models = settings.get("models", [])
        idx = settings.get("active_model", 0)
        if 0 <= idx < len(models):
            return deepcopy(models[idx])
        return None

    def get_active_model(self) -> dict | None:
        return self._active_model_for(self._current_settings)

    def get_draft_active_model(self) -> dict | None:
        proposed = {**self._draft_settings, "translation_backend": self._translation_backend.currentData(),
                    LOCAL_BACKEND: self._local_translation.get_settings()}
        return self._active_model_for(proposed)

    def has_saved_settings(self) -> bool:
        return SETTINGS_FILE.exists()
