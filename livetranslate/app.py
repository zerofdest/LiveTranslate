"""
LiveTranslate - Real-time translation using WASAPI loopback and CrispASR.
"""

from livetranslate.config.defaults import STARTUP_CONFIG, USER_DEFAULTS, DEFAULT_SOURCE_LANGUAGE, OVERLAY_DEFAULTS, DEFAULT_SUBTITLE_WIN_SETTINGS

import sys
import signal
import logging
import threading
import os
from copy import deepcopy
from datetime import datetime


from livetranslate.ui.message_box import SilentMessageBox
from livetranslate.translation.local.config import LOCAL_BACKEND, local_model_config
from livetranslate.pipeline.controller import LiveTranslateApp

from PyQt6.QtWidgets import QApplication, QSystemTrayIcon, QMenu, QDialog
from PyQt6.QtGui import (
    QAction,
    QActionGroup,
    QIcon,
    QPixmap,
    QPainter,
    QColor,
    QFont,
    QFontDatabase,
)
from PyQt6.QtCore import QTimer, Qt, QTranslator, QLibraryInfo

from livetranslate.ui.overlay import SubtitleOverlay
from livetranslate.ui.subtitle_window import SubtitleWindow
from livetranslate.ui.log_window import LogWindow
from livetranslate.ui.tray import WindowVisibilityAction, SilentTrayNotifications
from livetranslate.ui.settings.panel import ControlPanel
from livetranslate.config.settings import _load_saved_settings, _save_settings
from livetranslate.paths import SETTINGS_FILE, LOG_DIR, initialize_layout
from livetranslate.ui.dialogs import ModelEditDialog
from livetranslate.launcher import LAUNCHED_ENV, RESTART_EXIT_CODE, restart_after_exit
from livetranslate.i18n import (
    t, set_lang, get_lang, SOURCE_LANGUAGES, UI_LANGUAGES, DEFAULT_TARGET_LANGUAGE,
    target_languages_for_model, target_language_selection,
)


def setup_logging():
    log_dir = LOG_DIR
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / f"livetrans_{datetime.now():%Y%m%d_%H%M%S}.log"

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)

    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    file_handler.setFormatter(fmt)
    console_handler.setFormatter(fmt)

    logging.basicConfig(level=logging.DEBUG, handlers=[file_handler, console_handler])

    for noisy in (
        "httpcore",
        "httpx",
        "openai",
    ):
        logging.getLogger(noisy).setLevel(logging.WARNING)

    logging.info(f"Log file: {log_file}")

    logging.getLogger().setLevel(logging.WARNING)
    logging.getLogger("LiveTranslate").setLevel(logging.DEBUG)

    _logger = logging.getLogger("LiveTranslate")

    def _excepthook(exc_type, exc_value, exc_tb):
        _logger.critical("Uncaught exception", exc_info=(exc_type, exc_value, exc_tb))
        sys.__excepthook__(exc_type, exc_value, exc_tb)

    sys.excepthook = _excepthook

    def _thread_excepthook(args):
        _logger.critical(
            f"Uncaught exception in thread {args.thread}",
            exc_info=(args.exc_type, args.exc_value, args.exc_traceback),
        )

    threading.excepthook = _thread_excepthook

    return _logger


log = logging.getLogger("LiveTranslate")


def create_app_icon() -> QIcon:
    pix = QPixmap(64, 64)
    pix.fill(QColor(0, 0, 0, 0))
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setBrush(QColor(60, 130, 240))
    p.setPen(Qt.PenStyle.NoPen)
    p.drawRoundedRect(4, 4, 56, 56, 12, 12)
    p.setPen(QColor(255, 255, 255))
    p.setFont(QFont("Consolas", 28, QFont.Weight.Bold))
    p.drawText(pix.rect(), Qt.AlignmentFlag.AlignCenter, "LT")
    p.end()
    return QIcon(pix)


def load_config():
    return deepcopy(STARTUP_CONFIG)


def main():
    initialize_layout()
    setup_logging()
    log.info("LiveTranslate starting...")
    config = load_config()
    saved = _load_saved_settings()

    _active_idx = (saved or {}).get("active_model", USER_DEFAULTS["active_model"])
    _models = (saved or {}).get("models", [])
    if 0 <= _active_idx < len(_models):
        _m = _models[_active_idx]
        _model_info = f"{_m.get('name', '?')} ({_m.get('model', '?')})"
    else:
        _model_info = f"{config['translation']['model']} (default)"
    log.info(f"Config loaded: ASR=CrispASR, Translator={_model_info}")

    # Apply UI language before creating any widgets
    if saved and saved.get("ui_lang"):
        set_lang(saved["ui_lang"])

    os.environ["QT_LOGGING_RULES"] = (
        "qt.text.font.db=false;qt.qpa.fonts.warning=false"
    )
    app = QApplication(sys.argv)
    # Load the matching Qt catalog for standard dialogs and controls.
    qt_catalog = {"ja": "qtbase_ja", "zh_TW": "qtbase_zh_TW"}.get(get_lang())
    qt_translator = QTranslator(app)
    if qt_catalog and qt_translator.load(
        qt_catalog, QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
    ):
        app.installTranslator(qt_translator)
    app.setQuitOnLastWindowClosed(False)
    # Pin a guaranteed TrueType UI font to avoid DirectWrite failures on the
    # legacy "MS Sans Serif" bitmap font Windows may resolve as the default
    if "Segoe UI" in QFontDatabase.families():
        app.setFont(QFont("Segoe UI", 9))
    _app_icon = create_app_icon()
    app.setWindowIcon(_app_icon)

    if not SETTINGS_FILE.exists():
        saved = {}
        _save_settings(saved)
        SilentMessageBox.information(
            None,
            t("window_setup"),
            t("setup_crispasr_api_hint"),
        )

        dlg = ModelEditDialog(None, {
            "name": config["translation"]["model"],
            "api_base": config["translation"]["api_base"],
            "api_key": config["translation"]["api_key"],
            "model": config["translation"]["model"],
        })
        dlg.setWindowTitle(t("setup_api_title"))
        if dlg.exec() == QDialog.DialogCode.Accepted:
            data = dlg.get_data()
            if data.get("api_key"):
                saved["models"] = [data]
                saved["active_model"] = USER_DEFAULTS["active_model"]
                _save_settings(saved)
                log.info(f"Translation API configured: {data['name']}")
        # If user skips, ControlPanel will create default placeholder from config/defaults.py

    log_window = LogWindow()
    log_handler = log_window.get_handler()
    logging.getLogger().addHandler(log_handler)

    panel = ControlPanel(config, saved_settings=saved)

    overlay = SubtitleOverlay(config["subtitle"])
    if saved:
        ox = saved.get("overlay_x")
        oy = saved.get("overlay_y")
        ow = saved.get("overlay_w")
        oh = saved.get("overlay_h")
        if ox is not None and oy is not None:
            if SubtitleWindow._is_pos_visible(ox, oy):
                overlay.move(ox, oy)
            else:
                screen = QApplication.primaryScreen()
                geo = screen.availableGeometry()
                overlay.move(geo.right() - overlay.width() - OVERLAY_DEFAULTS["right_margin"], geo.bottom() - overlay.height() - OVERLAY_DEFAULTS["bottom_margin"])
        if ow and oh:
            overlay.resize(ow, oh)
    overlay.show()

    # Subtitle window
    subwin_cfg = panel.get_settings().get("subtitle_mode")
    subwin = SubtitleWindow(subwin_cfg)
    subwin_was_enabled = (subwin_cfg or {}).get("enabled", DEFAULT_SUBTITLE_WIN_SETTINGS["enabled"])

    live_trans = LiveTranslateApp(config)
    live_trans.set_overlay(overlay)
    live_trans.set_subtitle_window(subwin)
    live_trans.set_panel(panel)

    def _deferred_init():
        panel._apply_settings()
        models = panel.get_settings().get("models", [])
        active_idx = panel.get_settings().get("active_model", USER_DEFAULTS["active_model"])
        if panel.get_settings().get("translation_backend", USER_DEFAULTS["translation_backend"]) == LOCAL_BACKEND:
            overlay.set_models([local_model_config(panel.get_settings())], 0)
        else:
            overlay.set_models(models, active_idx)
        target = panel.get_settings().get("target_language", DEFAULT_TARGET_LANGUAGE)
        overlay.set_target_language(target)
        _sync_asr_language_controls()
        style = panel.get_settings().get("style")
        if style:
            overlay.apply_style(style)
        active_model = panel.get_active_model()
        if active_model:
            live_trans._on_model_changed(active_model)

    tray = QSystemTrayIcon()
    tray.setToolTip(t("tray_tooltip"))
    tray.setIcon(_app_icon)
    notifications = SilentTrayNotifications(tray)

    menu = QMenu()

    # --- Pause / Resume toggle ---
    pause_action = QAction(t("tray_pause"))
    _is_running = [True]  # mutable for closure

    def on_start():
        try:
            live_trans.start()
            overlay.set_running(True)
            _is_running[0] = True
            pause_action.setText(t("tray_pause"))
        except Exception as e:
            log.error(f"Start error: {e}", exc_info=True)

    def on_pause():
        live_trans.pause()
        overlay.set_running(False)
        _is_running[0] = False
        pause_action.setText(t("tray_resume"))

    def on_resume():
        live_trans.resume()
        overlay.set_running(True)
        _is_running[0] = True
        pause_action.setText(t("tray_pause"))

    def on_toggle_pause():
        if _is_running[0]:
            on_pause()
        else:
            on_resume()

    pause_action.triggered.connect(on_toggle_pause)
    menu.addAction(pause_action)
    menu.addSeparator()

    # --- Show/hide overlay ---
    overlay_toggle_action = QAction(t("tray_hide_overlay"))

    _hide_notified = [False]

    def on_toggle_overlay():
        if overlay.isVisible():
            overlay.hide()
            overlay_toggle_action.setText(t("tray_show_overlay"))
            if not _hide_notified[0]:
                _hide_notified[0] = True
                notifications.show_message(
                    "LiveTranslate",
                    t("hide_tray_hint"),
                    3000,
                )
        else:
            overlay.show()
            overlay.raise_()
            overlay_toggle_action.setText(t("tray_hide_overlay"))

    overlay_toggle_action.triggered.connect(on_toggle_overlay)
    menu.addAction(overlay_toggle_action)

    # --- Subtitle window toggle ---
    def _save_overlay_pos():
        settings = panel.get_settings()
        pos = overlay.pos()
        size = overlay.size()
        settings["overlay_x"] = pos.x()
        settings["overlay_y"] = pos.y()
        settings["overlay_w"] = size.width()
        settings["overlay_h"] = size.height()
        panel._current_settings.update({
            "overlay_x": pos.x(), "overlay_y": pos.y(),
            "overlay_w": size.width(), "overlay_h": size.height(),
        })
        _save_settings(settings)

    overlay.position_changed.connect(_save_overlay_pos)

    subwin_toggle_action = QAction(t("subwin_show"), checkable=True)

    def _save_subwin_state():
        settings = panel.get_settings()
        sm = settings.get("subtitle_mode") or {}
        sm["enabled"] = subwin.isVisible()
        pos = subwin.pos()
        sm["window_x"] = pos.x()
        sm["window_y"] = pos.y()
        settings["subtitle_mode"] = sm
        panel._current_settings["subtitle_mode"] = sm
        _save_settings(settings)

    _subwin_notified = [False]

    def on_toggle_subwin(checked):
        if checked:
            subwin.show()
            subwin.raise_()
            if not _subwin_notified[0]:
                _subwin_notified[0] = True
                notifications.show_message(
                    "LiveTranslate",
                    t("subwin_drag_hint"),
                    3000,
                )
        else:
            subwin.hide()
        overlay.set_subtitle_checked(checked)
        _save_subwin_state()

    subwin_toggle_action.toggled.connect(on_toggle_subwin)
    subwin.position_changed.connect(_save_subwin_state)

    # Sync when subtitle window is manually closed (e.g. Alt+F4)
    def _on_subwin_closed():
        subwin_toggle_action.blockSignals(True)
        subwin_toggle_action.setChecked(False)
        subwin_toggle_action.blockSignals(False)
        overlay.set_subtitle_checked(False)
        _save_subwin_state()

    subwin.window_closed.connect(_on_subwin_closed)

    # Restore subtitle window visibility from saved state
    if subwin_was_enabled:
        subwin_toggle_action.setChecked(True)

    menu.addAction(subwin_toggle_action)

    # Quick toggle for subtitle-window click-through (mirrors the settings checkbox).
    subwin_ct_action = QAction(t("subwin_click_through_tray"), checkable=True)
    _subwin_init = panel.get_settings().get("subtitle_mode") or {}
    subwin_ct_action.setChecked(bool(_subwin_init.get("click_through", DEFAULT_SUBTITLE_WIN_SETTINGS["click_through"])))

    def on_toggle_subwin_ct(checked):
        subwin.set_click_through(checked)
        settings = panel.get_settings()
        sm = settings.get("subtitle_mode") or {}
        sm["click_through"] = checked
        settings["subtitle_mode"] = sm
        panel._current_settings["subtitle_mode"] = sm
        _save_settings(settings)
        panel.sync_external_subtitle_click_through(checked)

    subwin_ct_action.toggled.connect(on_toggle_subwin_ct)
    menu.addAction(subwin_ct_action)

    # Connect overlay subtitle button
    def _on_overlay_subtitle_toggle():
        subwin_toggle_action.setChecked(not subwin_toggle_action.isChecked())

    overlay.subtitle_toggled.connect(_on_overlay_subtitle_toggle)

    # Connect panel subtitle settings changes
    def _on_panel_subtitle_changed(s):
        subwin.apply_settings(s)
        subwin_ct_action.blockSignals(True)
        subwin_ct_action.setChecked(bool(s.get("click_through", DEFAULT_SUBTITLE_WIN_SETTINGS["click_through"])))
        subwin_ct_action.blockSignals(False)

    panel.subtitle_settings_changed.connect(_on_panel_subtitle_changed)

    def _on_reset_positions():
        screen = QApplication.primaryScreen()
        geo = screen.availableGeometry()
        subwin.move(100, 100)
        _save_subwin_state()
        ow, oh = overlay.width(), overlay.height()
        overlay.move(geo.right() - ow - 50, geo.bottom() - oh - 100)
        _save_overlay_pos()

    panel.reset_positions.connect(_on_reset_positions)

    menu.addSeparator()

    # --- Show log / panel ---
    log_action = WindowVisibilityAction(t("tray_show_log"), log_window, menu)
    panel_action = WindowVisibilityAction(t("tray_show_panel"), panel, menu)

    menu.addAction(panel_action)
    menu.addAction(log_action)
    glossary_action = QAction(t("tray_glossary"), menu)
    glossary_action.triggered.connect(panel.open_glossary)
    menu.addAction(glossary_action)

    # UI language selection shares the control panel setting.
    ui_lang_menu = QMenu(t("tray_menu_ui_lang"))
    ui_lang_group = QActionGroup(ui_lang_menu)
    ui_lang_group.setExclusive(True)
    ui_lang_actions = {}
    for code, name in UI_LANGUAGES:
        action = QAction(name, ui_lang_group, checkable=True)
        ui_lang_actions[code] = action
        ui_lang_menu.addAction(action)
        action.triggered.connect(lambda checked=False, lang=code: _stage_ui_language(lang))

    def _sync_ui_language_menu(*_):
        action = ui_lang_actions.get(panel.get_settings().get("ui_lang", get_lang()))
        if action is not None:
            action.setChecked(True)

    def _stage_ui_language(lang):
        # This setting needs Confirm (and potentially a restart), even via tray.
        panel.show()
        panel.raise_()
        panel._ui_lang_combo.setCurrentIndex(panel._ui_lang_combo.findData(lang))
        _sync_ui_language_menu()

    panel.settings_changed.connect(_sync_ui_language_menu)
    ui_lang_menu.aboutToShow.connect(_sync_ui_language_menu)
    _sync_ui_language_menu()
    menu.addMenu(ui_lang_menu)
    menu.addSeparator()

    # --- Overlay submenu (click-through, topmost, auto-scroll, taskbar) ---
    overlay_menu = QMenu(t("tray_menu_overlay"))

    ct_action = QAction(t("click_through"), checkable=True)
    topmost_action = QAction(t("top_most"), checkable=True)
    topmost_action.setChecked(True)
    autoscroll_action = QAction(t("auto_scroll"), checkable=True)
    autoscroll_action.setChecked(True)
    taskbar_action = QAction(t("taskbar"), checkable=True)

    # Tray → overlay sync
    ct_action.toggled.connect(lambda v: overlay._handle._ct_check.setChecked(v))
    topmost_action.toggled.connect(
        lambda v: overlay._handle._topmost_check.setChecked(v)
    )
    autoscroll_action.toggled.connect(
        lambda v: overlay._handle._auto_scroll.setChecked(v)
    )
    taskbar_action.toggled.connect(
        lambda v: overlay._handle._taskbar_check.setChecked(v)
    )

    # Overlay → tray sync
    overlay._handle.click_through_toggled.connect(lambda v: ct_action.setChecked(v))
    overlay._handle.topmost_toggled.connect(lambda v: topmost_action.setChecked(v))
    overlay._handle.auto_scroll_toggled.connect(
        lambda v: autoscroll_action.setChecked(v)
    )
    overlay._handle.taskbar_toggled.connect(lambda v: taskbar_action.setChecked(v))

    overlay_menu.addAction(ct_action)
    overlay_menu.addAction(topmost_action)
    overlay_menu.addAction(autoscroll_action)
    overlay_menu.addAction(taskbar_action)
    menu.addMenu(overlay_menu)

    # --- Model submenu ---
    model_menu = QMenu(t("tray_menu_model"))
    model_action_group = QActionGroup(model_menu)
    model_action_group.setExclusive(True)

    def _rebuild_model_menu():
        for a in model_action_group.actions():
            model_action_group.removeAction(a)
        model_menu.clear()
        settings = panel.get_settings()
        models = settings.get("models", [])
        active = settings.get("active_model", USER_DEFAULTS["active_model"])
        if settings.get("translation_backend", USER_DEFAULTS["translation_backend"]) == LOCAL_BACKEND:
            models = [local_model_config(settings)]
            active = 0
        for i, m in enumerate(models):
            name = m.get("name", m.get("model", "?"))
            action = QAction(name, checkable=True)
            if i == active:
                action.setChecked(True)
            model_action_group.addAction(action)
            action.triggered.connect(lambda checked, idx=i: _on_tray_model_switch(idx))
            model_menu.addAction(action)

    def _on_tray_model_switch(index):
        if panel.get_settings().get("translation_backend", USER_DEFAULTS["translation_backend"]) == LOCAL_BACKEND:
            return
        models = panel.get_settings().get("models", [])
        if 0 <= index < len(models):
            from livetranslate.config.settings import _save_settings

            settings = panel.get_settings()
            settings["active_model"] = index
            panel._current_settings["active_model"] = index
            _save_settings(settings)
            panel.sync_external_active_model(index)
            live_trans._on_model_changed(models[index])
            overlay.set_models(models, index)

    def on_overlay_model_switch(index):
        if panel.get_settings().get("translation_backend", USER_DEFAULTS["translation_backend"]) == LOCAL_BACKEND:
            return
        models = panel.get_settings().get("models", [])
        if 0 <= index < len(models):
            from livetranslate.config.settings import _save_settings

            settings = panel.get_settings()
            settings["active_model"] = index
            panel._current_settings["active_model"] = index
            _save_settings(settings)
            panel.sync_external_active_model(index)
            live_trans._on_model_changed(models[index])
        _rebuild_model_menu()

    model_menu.aboutToShow.connect(_rebuild_model_menu)
    menu.addMenu(model_menu)

    # --- Target language submenu ---
    lang_menu = QMenu(t("tray_menu_target_lang"))
    lang_action_group = QActionGroup(lang_menu)
    lang_action_group.setExclusive(True)
    _lang_actions = {}

    def _rebuild_target_language_menu():
        for action in list(_lang_actions.values()):
            lang_action_group.removeAction(action)
        lang_menu.clear()
        _lang_actions.clear()
        model = panel.get_active_model()
        current = target_language_selection(
            panel.get_settings().get("target_language", DEFAULT_TARGET_LANGUAGE), model,
        )
        for code, name in target_languages_for_model(model):
            action = QAction(f"{code} - {name}", lang_menu, checkable=True)
            lang_action_group.addAction(action)
            action.triggered.connect(lambda checked, lc=code: _on_tray_lang_switch(lc))
            lang_menu.addAction(action)
            _lang_actions[code] = action
            action.setChecked(code == current)

    lang_menu.aboutToShow.connect(_rebuild_target_language_menu)

    def _on_tray_lang_switch(lang_code):
        overlay.set_target_language(lang_code)
        live_trans._on_target_language_changed(lang_code)
        from livetranslate.config.settings import _save_settings

        settings = panel.get_settings()
        settings["target_language"] = lang_code
        panel._current_settings["target_language"] = lang_code
        _save_settings(settings)

    # Overlay → tray lang sync
    def _on_overlay_lang_changed(lang_code):
        if lang_code in _lang_actions:
            _lang_actions[lang_code].setChecked(True)

    overlay.target_language_changed.connect(_on_overlay_lang_changed)

    menu.addMenu(lang_menu)

    # --- ASR language hint submenu ---
    asr_lang_menu = QMenu(t("tray_menu_asr_lang"))
    asr_lang_action_group = QActionGroup(asr_lang_menu)
    asr_lang_action_group.setExclusive(True)
    _asr_lang_actions = {}
    for code, name in SOURCE_LANGUAGES:
        label = t("asr_lang_auto") if code == "auto" else name
        action = QAction(f"{code} - {label}", checkable=True)
        asr_lang_action_group.addAction(action)
        action.triggered.connect(lambda checked, c=code: _on_tray_asr_lang(c))
        asr_lang_menu.addAction(action)
        _asr_lang_actions[code] = action

    def _sync_asr_language_controls(*_):
        code = panel.get_settings().get("asr_language", DEFAULT_SOURCE_LANGUAGE)
        overlay.set_source_language(code)
        if code in _asr_lang_actions:
            _asr_lang_actions[code].setChecked(True)

    def _on_tray_asr_lang(code):
        settings = panel.get_settings()
        if code == settings.get("asr_language", DEFAULT_SOURCE_LANGUAGE):
            _sync_asr_language_controls()
            return
        settings["asr_language"] = code
        if not _save_settings(settings):
            _sync_asr_language_controls()
            SilentMessageBox.warning(panel, panel.windowTitle(), t("settings_save_failed"))
            return
        panel._current_settings["asr_language"] = code
        panel.sync_external_asr_language(code)
        panel._apply_settings()


    menu.addMenu(asr_lang_menu)
    menu.addSeparator()

    # --- Export submenu ---
    export_menu = QMenu(t("export_menu"))
    export_orig_action = QAction(t("export_original"))
    export_trans_action = QAction(t("export_translation"))
    export_all_action = QAction(t("export_all"))
    export_orig_action.triggered.connect(lambda: overlay.export_messages("original", parent=panel))
    export_trans_action.triggered.connect(lambda: overlay.export_messages("translation", parent=panel))
    export_all_action.triggered.connect(lambda: overlay.export_messages("both", parent=panel))
    export_menu.addAction(export_orig_action)
    export_menu.addAction(export_trans_action)
    export_menu.addAction(export_all_action)
    menu.addMenu(export_menu)
    menu.addSeparator()

    # --- Quit ---
    quit_action = QAction(t("quit"))

    shutting_down = False

    def shutdown(exit_code):
        nonlocal shutting_down
        if shutting_down:
            return
        shutting_down = True
        try:
            live_trans.stop()
        finally:
            app.exit(exit_code)

    def on_quit():
        shutdown(0)

    def on_restart():
        if shutting_down:
            return
        managed = bool(os.environ.get(LAUNCHED_ENV))
        if not managed:
            try:
                restart_after_exit()
            except OSError as error:
                log.error("Could not start the restart launcher: %s", error)
                SilentMessageBox.warning(panel, panel.windowTitle(), t("settings_restart_failed"))
                return
        shutdown(RESTART_EXIT_CODE if managed else 0)

    panel.restart_requested.connect(on_restart)
    quit_action.triggered.connect(on_quit)
    menu.addAction(quit_action)

    # --- Connect overlay signals ---
    overlay.settings_requested.connect(panel_action.toggle_window)
    overlay.target_language_changed.connect(live_trans._on_target_language_changed)

    overlay.source_language_changed.connect(_on_tray_asr_lang)
    panel.settings_changed.connect(_sync_asr_language_controls)
    _sync_asr_language_controls()
    overlay.model_switch_requested.connect(on_overlay_model_switch)
    overlay.start_requested.connect(on_resume)
    overlay.stop_requested.connect(on_pause)
    overlay.hide_requested.connect(on_toggle_overlay)
    overlay.quit_requested.connect(on_quit)

    tray.setContextMenu(menu)
    tray.show()

    def _on_memory_warning(rss_mb: float):
        notifications.show_message(
            "LiveTranslate",
            t("mem_warning_msg").format(rss=int(rss_mb)),
            10000,
            warning=True,
        )

    live_trans.set_memory_warning_callback(_on_memory_warning)

    def _initialize_and_start():
        # Load the committed runtime configuration before capture starts. The
        # launcher repeats this initialization when the GUI exits with 75.
        _deferred_init()
        on_start()

    QTimer.singleShot(100, _initialize_and_start)
    signal.signal(signal.SIGINT, lambda *_: on_quit())
    timer = QTimer()
    timer.timeout.connect(lambda: None)
    timer.start(200)

    try:
        exit_code = app.exec()
    finally:
        if not shutting_down:
            live_trans.stop()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
