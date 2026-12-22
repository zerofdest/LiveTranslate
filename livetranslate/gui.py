"""Qt and pipeline setup, imported after the native ASR preload starts."""
import logging
import signal
import sys

from livetranslate.config.defaults import USER_DEFAULTS, OVERLAY_DEFAULTS, DEFAULT_SUBTITLE_WIN_SETTINGS
from livetranslate.startup import gui_step, mark

from livetranslate.ui.message_box import SilentMessageBox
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
from livetranslate.ui.settings.runtime_validation import RuntimeProbe
from livetranslate.config.ipc import managed_request
from livetranslate.config.service import SettingsService
from livetranslate.ui.quick_selection import QuickSelectionControls
from livetranslate.ui.dialogs import ModelEditDialog
from livetranslate.launch_entry import RESTART_EXIT_CODE, restart_after_exit
from livetranslate.i18n import t, set_lang, get_lang, UI_LANGUAGES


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


def run_gui(config, saved, settings_exist, managed, preloaded, translation_readiness, publish_startup_trace):
    _active_idx = (saved or {}).get("active_model", USER_DEFAULTS["active_model"])
    _models = (saved or {}).get("models", [])
    if isinstance(_models, list) and isinstance(_active_idx, int) and 0 <= _active_idx < len(_models) and isinstance(_models[_active_idx], dict):
        _m = _models[_active_idx]
        _model_info = f"{_m.get('name', '?')} ({_m.get('model', '?')})"
    else:
        _model_info = f"{config['translation']['model']} (default)"
    log.info(f"Config loaded: ASR=CrispASR, Translator={_model_info}")

    # Apply UI language before creating any widgets
    if saved and saved.get("ui_lang"):
        set_lang(saved["ui_lang"])

    mark("GUI initialization started")
    app = QApplication(sys.argv)
    mark("QApplication initialized")
    # Load the matching Qt catalog for standard dialogs and controls.
    qt_catalog = {"ja": "qtbase_ja", "zh_TW": "qtbase_zh_TW"}.get(get_lang())
    qt_translator = QTranslator(app)
    if qt_catalog and qt_translator.load(
        qt_catalog, QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
    ):
        app.installTranslator(qt_translator)
    app.setQuitOnLastWindowClosed(False)
    gui_step("Qt language configured")
    # Pin a guaranteed TrueType UI font to avoid DirectWrite failures on the
    # legacy "MS Sans Serif" bitmap font Windows may resolve as the default
    font_families = QFontDatabase.families()
    gui_step("Qt font families enumerated")
    if "Segoe UI" in font_families:
        app.setFont(QFont("Segoe UI", 9))
    gui_step("Application font configured")
    _app_icon = create_app_icon()
    app.setWindowIcon(_app_icon)
    gui_step("Application icon configured")

    service = SettingsService(config, saved or {})
    pending_commit = [None]
    restart_pending = [False]
    retry_timer = QTimer(app)
    retry_timer.setInterval(1000)

    def flush_settings():
        payload = pending_commit[0]
        if payload is None:
            retry_timer.stop()
            return True
        try:
            reply = managed_request("commit", **payload)
            if reply.get("revision") != payload["revision"]:
                raise OSError("Settings revision was not acknowledged")
        except (OSError, ValueError, TypeError) as error:
            log.warning("Settings saved but supervisor synchronization pending: %s", error)
            if not retry_timer.isActive():
                retry_timer.start()
                QTimer.singleShot(0, lambda: SilentMessageBox.warning(
                    None, t("error_title"), t("settings_sync_pending"))
                    if pending_commit[0] is not None else None)
            return False
        pending_commit[0] = None
        retry_timer.stop()
        log.debug("Settings synchronization acknowledged: revision=%s", payload["revision"])
        return True

    def queue_settings(saved_settings, restart, revision):
        if not restart:
            restart_pending[0] = False
        pending_commit[0] = {"saved": saved_settings, "restart": restart, "revision": revision}
        flush_settings()

    if managed:
        service.persisted_changed.connect(queue_settings)
    if not settings_exist:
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
        changes = {}
        if dlg.exec() == QDialog.DialogCode.Accepted:
            data = dlg.get_data()
            if data.get("api_key"):
                changes = {"models": [data], "active_model": USER_DEFAULTS["active_model"]}
        if not service.commit_changes(changes, origin="setup", force_write=True):
            SilentMessageBox.warning(None, t("window_setup"), t("settings_save_failed"))

    service.initialize_effective()
    gui_step("Effective settings initialized")

    log_window = LogWindow()
    log_handler = log_window.get_handler()
    logging.getLogger().addHandler(log_handler)
    gui_step("Log window initialized")

    panel = ControlPanel(config, settings_service=service)
    gui_step("Settings panel initialized")
    saved = service.select("overlay_x", "overlay_y", "overlay_w", "overlay_h")

    overlay = SubtitleOverlay(config["subtitle"], style=service.get("style"))
    gui_step("Overlay constructed")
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
    gui_step("Overlay show called")
    overlay.show()
    mark("Overlay initialized")

    # Subtitle window
    subwin_cfg = service.get("subtitle_mode")
    subwin = SubtitleWindow(subwin_cfg)
    gui_step("Subtitle window initialized")

    live_trans = LiveTranslateApp(config)
    live_trans.adopt_preloaded(preloaded)
    live_trans.translation_readiness = translation_readiness
    live_trans.set_overlay(overlay)
    live_trans.set_subtitle_window(subwin)
    live_trans.set_panel(panel)
    live_trans.bind_settings(service)

    tray = QSystemTrayIcon()
    tray.setToolTip(t("tray_tooltip"))
    tray.setIcon(_app_icon)
    notifications = SilentTrayNotifications(tray)

    menu = QMenu()

    # --- Show/hide overlay ---
    overlay_toggle_action = WindowVisibilityAction(
        t("tray_show_overlay"), overlay, menu, visible_text=t("tray_hide_overlay"))
    hide_notified = False

    def notify_overlay_hidden():
        nonlocal hide_notified
        if not overlay.isVisible() and not hide_notified:
            hide_notified = True
            notifications.show_message("LiveTranslate", t("hide_tray_hint"), 3000)

    overlay_toggle_action.triggered.connect(notify_overlay_hidden)
    menu.addAction(overlay_toggle_action)

    # --- Committed window state ---
    subwin_toggle_action = QAction(t("subwin_show"), menu, checkable=True)
    subwin_ct_action = QAction(t("subwin_click_through_tray"), menu, checkable=True)
    _subwin_notified = False
    initial_overlay_geometry = overlay.geometry()
    initial_subwin_position = subwin.pos()
    overlay._pos_save_timer.stop()

    def _commit(changes, *, origin="external", restore=None):
        result = service.commit_changes(changes, origin=origin)
        if not result:
            if restore is not None:
                restore()
            SilentMessageBox.warning(panel, panel.windowTitle(), t("settings_save_failed"))
        return bool(result)

    def _restore_overlay_geometry():
        current = service.select("overlay_x", "overlay_y", "overlay_w", "overlay_h")
        geo = initial_overlay_geometry
        x, y = current.get("overlay_x"), current.get("overlay_y")
        overlay.move(geo.x() if x is None else x, geo.y() if y is None else y)
        overlay.resize(current.get("overlay_w") or geo.width(), current.get("overlay_h") or geo.height())
        overlay._pos_save_timer.stop()

    def _restore_subwin_position():
        current = service.get("subtitle_mode") or {}
        x, y = current.get("window_x"), current.get("window_y")
        subwin.move(x if x is not None else initial_subwin_position.x(),
                    y if y is not None else initial_subwin_position.y())

    def _save_overlay_pos():
        pos, size = overlay.pos(), overlay.size()
        _commit({"overlay_x": pos.x(), "overlay_y": pos.y(),
                 "overlay_w": size.width(), "overlay_h": size.height()},
                origin="overlay_geometry", restore=_restore_overlay_geometry)

    def _save_subwin_pos():
        pos = subwin.pos()
        _commit({"subtitle_mode": {"window_x": pos.x(), "window_y": pos.y()}},
                origin="subtitle_geometry", restore=_restore_subwin_position)

    def _sync_subtitle_state(previous=None, current=None, origin="restore"):
        nonlocal _subwin_notified
        current = current if current is not None else service.select("subtitle_mode", "overlay_x", "overlay_y", "overlay_w", "overlay_h")
        old = (previous or {}).get("subtitle_mode") or {}
        sm = current.get("subtitle_mode") or {}
        ignored = {"window_x", "window_y", "enabled", "click_through"}
        blocked = subwin.blockSignals(True)
        try:
            if origin not in ("startup", "restore") and {k: v for k, v in old.items() if k not in ignored} != {
                    k: v for k, v in sm.items() if k not in ignored}:
                subwin.apply_settings(sm)
            enabled = bool(sm.get("enabled", DEFAULT_SUBTITLE_WIN_SETTINGS["enabled"]))
            click_through = bool(sm.get("click_through", DEFAULT_SUBTITLE_WIN_SETTINGS["click_through"]))
            # Only triggered (user input) commits; programmatic check changes
            # also refresh the overlay button without causing another save.
            subwin_toggle_action.setChecked(enabled)
            subwin_ct_action.setChecked(click_through)
            if enabled and not subwin.isVisible():
                subwin.show()
                subwin.raise_()
                if not _subwin_notified and origin != "startup":
                    _subwin_notified = True
                    notifications.show_message("LiveTranslate", t("subwin_drag_hint"), 3000)
            elif not enabled and subwin.isVisible():
                subwin.hide()
            if origin == "startup" or old.get("click_through") != click_through:
                subwin.set_click_through(click_through)
            if origin not in ("startup", "restore", "subtitle_geometry") and any(
                    old.get(k) != sm.get(k) for k in ("window_x", "window_y")):
                _restore_subwin_position()
            if origin not in ("startup", "restore", "overlay_geometry") and any(
                    (previous or {}).get(k) != current.get(k) for k in ("overlay_x", "overlay_y", "overlay_w", "overlay_h")):
                _restore_overlay_geometry()
        finally:
            subwin.blockSignals(blocked)

    def _on_window_settings_commit(previous, current, origin):
        if origin in ("overlay_geometry", "subtitle_geometry"):
            return
        if (origin == "startup" or previous.get("subtitle_mode") != current.get("subtitle_mode")
                or any(previous.get(k) != current.get(k) for k in ("overlay_x", "overlay_y", "overlay_w", "overlay_h"))):
            _sync_subtitle_state(previous, current, origin)

    def _toggle_subtitle(checked):
        _commit({"subtitle_mode": {"enabled": checked}}, restore=_sync_subtitle_state)

    def _on_subwin_closed():
        # Qt hides the widget after closeEvent; restore visibility after that
        # event if persisting the user's close request failed.
        if not _commit({"subtitle_mode": {"enabled": False}}):
            QTimer.singleShot(0, _sync_subtitle_state)

    subwin_toggle_action.triggered.connect(_toggle_subtitle)
    subwin_ct_action.triggered.connect(
        lambda checked: _commit({"subtitle_mode": {"click_through": checked}}, restore=_sync_subtitle_state))
    overlay.position_changed.connect(_save_overlay_pos)
    subwin.position_changed.connect(_save_subwin_pos)
    subwin.window_closed.connect(_on_subwin_closed)
    service.committed.connect(_on_window_settings_commit)
    menu.addAction(subwin_toggle_action)
    menu.addAction(subwin_ct_action)

    def _reset_positions_patch():
        geo = QApplication.primaryScreen().availableGeometry()
        ow, oh = overlay.width(), overlay.height()
        return {"overlay_x": geo.right() - ow - 50, "overlay_y": geo.bottom() - oh - 100,
                "overlay_w": ow, "overlay_h": oh,
                "subtitle_mode": {"window_x": 100, "window_y": 100}}

    panel.reset_positions_provider = _reset_positions_patch

    menu.addSeparator()

    # --- Show log / panel ---
    log_action = WindowVisibilityAction(t("tray_show_log"), log_window, menu)
    panel_action = WindowVisibilityAction(t("tray_show_panel"), panel, menu)

    menu.addAction(panel_action)
    menu.addAction(log_action)
    glossary_action = menu.addAction(t("tray_glossary"), panel.open_glossary)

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
        action = ui_lang_actions.get(service.get("ui_lang", get_lang()))
        if action is not None:
            action.setChecked(True)

    def _stage_ui_language(lang):
        # This setting needs Confirm (and potentially a restart), even via tray.
        panel.show()
        panel.raise_()
        panel._ui_lang_combo.setCurrentIndex(panel._ui_lang_combo.findData(lang))
        _sync_ui_language_menu()

    service.committed.connect(_sync_ui_language_menu)
    ui_lang_menu.aboutToShow.connect(_sync_ui_language_menu)
    _sync_ui_language_menu()
    menu.addMenu(ui_lang_menu)
    menu.addSeparator()

    # --- Overlay submenu (click-through, topmost, auto-scroll, taskbar) ---
    overlay_menu = menu.addMenu(t("tray_menu_overlay"))
    overlay_menu.addActions(list(overlay.option_actions.values()))

    # Shared ASR/translation model and language selectors (tray + overlay).
    quick_selection = QuickSelectionControls(service, panel, overlay, menu, _commit)
    menu.addSeparator()

    # --- Export submenu ---
    export_menu = menu.addMenu(t("export_menu"))
    for label, mode in (
        ("export_original", "original"),
        ("export_translation", "translation"),
        ("export_all", "both"),
    ):
        export_menu.addAction(t(label), lambda checked=False, mode=mode:
                              overlay.export_messages(mode, parent=panel))
    menu.addSeparator()

    # --- Quit ---
    shutting_down = False

    def shutdown(exit_code):
        nonlocal shutting_down
        if shutting_down:
            return
        shutting_down = True
        # Return from the current Settings/QProcess callback first. Cleanup
        # runs once after exec() returns, before Qt destroys any GUI objects.
        app.exit(exit_code)

    def on_quit():
        shutdown(0)

    def on_restart():
        if shutting_down:
            return
        if managed and not flush_settings():
            restart_pending[0] = True
            return
        restart_pending[0] = False
        if not managed:
            try:
                restart_after_exit()
            except OSError as error:
                log.error("Could not start the restart launcher: %s", error)
                SilentMessageBox.warning(panel, panel.windowTitle(), t("settings_restart_failed"))
                return
        shutdown(RESTART_EXIT_CODE if managed else 0)

    def retry_settings_sync():
        if flush_settings() and restart_pending[0]:
            on_restart()

    retry_timer.timeout.connect(retry_settings_sync)
    service.restart_requested.connect(on_restart)
    quit_action = menu.addAction(t("quit"), on_quit)

    # Each header button triggers the exact same action as the tray menu.
    overlay.bind_actions(
        hide=overlay_toggle_action, subtitle=subwin_toggle_action,
        settings=panel_action, glossary=glossary_action, quit=quit_action,
    )

    tray.setContextMenu(menu)
    tray.show()
    mark("Tray initialized")

    def _on_memory_warning(rss_mb: float):
        notifications.show_message(
            "LiveTranslate",
            t("mem_warning_msg").format(rss=int(rss_mb)),
            10000,
            warning=True,
        )

    live_trans.set_memory_warning_callback(_on_memory_warning)

    def _initialize_and_start():
        if shutting_down:
            return
        gui_step("Startup callback entered")
        try:
            service.publish_initial()
            gui_step("Initial settings published")
            live_trans.start()
            gui_step("Pipeline start returned")
        except Exception as error:
            mark(f"FAILED: GUI pipeline: {str(error)[:250]}")
            log.error("Start error: %s", error, exc_info=True)
        finally:
            publish_startup_trace()

    startup_timer = QTimer(app)
    startup_timer.setSingleShot(True)
    startup_timer.timeout.connect(_initialize_and_start)
    mark("GUI ready")
    startup_timer.start(0)
    signal.signal(signal.SIGINT, lambda *_: on_quit())
    timer = QTimer()
    timer.timeout.connect(lambda: None)
    timer.start(200)

    try:
        gui_step("GUI event loop entered")
        exit_code = app.exec()
    finally:
        shutting_down = True
        startup_timer.stop()
        retry_timer.stop()
        timer.stop()
        # Stop routing logs to Qt before destroying windows. File and console
        # logging stay active throughout pipeline drain and process teardown.
        logging.getLogger().removeHandler(log_handler)
        log_handler.close()
        try:
            live_trans.stop()
        finally:
            # QAction belongs to the menu, not the watched top-level window.
            # Detach explicitly before hiding windows or destroying the menu.
            for action in (overlay_toggle_action, log_action, panel_action):
                action.detach()
            panel.hide()
            RuntimeProbe.shutdown_all()
            log_window.hide()
            tray.hide()
            tray.setContextMenu(None)
    return exit_code

