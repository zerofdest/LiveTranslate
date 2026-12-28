//! Native tray menu and a route back to a hidden or click-through overlay.
use std::{collections::HashMap, sync::Mutex};
use tauri::{
    menu::{CheckMenuItem, Menu, MenuItem, PredefinedMenuItem, Submenu},
    tray::{MouseButton, MouseButtonState, TrayIconBuilder, TrayIconEvent},
    AppHandle, Emitter, Manager, State, Wry,
};

type Labels = HashMap<String, String>;
type Choices = HashMap<String, Vec<(String, String, bool)>>;
type Checks = HashMap<String, (CheckMenuItem<Wry>, bool)>;

#[derive(Default, Clone, PartialEq)]
struct Contents {
    labels: Labels,
    choices: Choices,
    subtitle: bool,
}

#[derive(Default)]
pub struct Tray {
    contents: Mutex<Contents>,
    // Menu events run on the UI thread. Never wait there for an async
    // rebuild that may itself be waiting for UI-thread menu operations.
    checks: Mutex<Checks>,
}

impl Contents {
    fn label(&self, key: &str, default: &str) -> String {
        self.labels
            .get(key)
            .map(String::as_str)
            .unwrap_or(default)
            .replace('&', "&&")
    }

    fn build(&self, app: &AppHandle) -> tauri::Result<(Menu<Wry>, Checks)> {
        let menu = Menu::new(app)?;
        let item = |id: &str, fallback: &str| {
            MenuItem::with_id(app, id, self.label(id, fallback), true, None::<&str>)
        };
        let mut checks = Checks::new();
        let mut check =
            |id: &str, text: String, checked: bool| -> tauri::Result<CheckMenuItem<Wry>> {
                let item = CheckMenuItem::with_id(app, id, text, true, checked, None::<&str>)?;
                checks.insert(id.to_owned(), (item.clone(), checked));
                Ok(item)
            };
        let separator = || menu.append(&PredefinedMenuItem::separator(app)?);
        menu.append(&item("settings", "Settings")?)?;
        menu.append(&item("logs", "Logs")?)?;
        menu.append(&check(
            "subtitle",
            self.label("subtitle", "Subtitle window"),
            self.subtitle,
        )?)?;
        separator()?;
        for (key, title, fallback) in [
            ("source", "source", "Source language"),
            ("target", "target", "Target language"),
            ("asr", "asr", "ASR model"),
            ("translation", "models", "Translation model"),
            ("ui", "ui", "UI language"),
        ] {
            let Some(options) = self.choices.get(key).filter(|items| !items.is_empty()) else {
                continue;
            };
            let group = Submenu::new(app, self.label(title, fallback), true)?;
            for (value, name, checked) in options {
                let id = format!("{key}:{value}");
                group.append(&check(&id, name.replace('&', "&&"), *checked)?)?;
            }
            menu.append(&group)?;
        }
        menu.append(&item("glossary", "Glossary")?)?;
        separator()?;
        menu.append(&item("restart", "Restart")?)?;
        menu.append(&item("quit", "Quit")?)?;
        Ok((menu, checks))
    }
}

impl Tray {
    fn replace_checks(&self, checks: Checks) {
        // Drop old native handles after releasing the event-side lock.
        let old = {
            let mut active = self.checks.lock().unwrap_or_else(|e| e.into_inner());
            std::mem::replace(&mut *active, checks)
        };
        drop(old);
    }

    fn restore_check(&self, id: &str) {
        let item = self.checks.lock().ok().and_then(|map| map.get(id).cloned());
        if let Some((item, committed)) = item {
            // A click can auto-toggle a native item. Keep the saved selection
            // while the renderer requests confirmation, downloads or validates.
            let _ = item.set_checked(committed);
        }
    }

    fn update(
        &self,
        app: &AppHandle,
        labels: Option<Labels>,
        choices: Option<(Choices, bool)>,
    ) -> Result<(), String> {
        let Some(icon) = app.tray_by_id("live") else {
            return Ok(());
        };
        let mut contents = self.contents.lock().map_err(|e| e.to_string())?;
        let mut next = contents.clone();
        if let Some(new) = labels {
            next.labels = new;
        }
        if let Some((items, subtitle)) = choices {
            next.choices = items;
            next.subtitle = subtitle;
        }
        if *contents == next {
            return Ok(());
        }
        let (menu, checks) = next.build(app).map_err(|e| e.to_string())?;
        icon.set_menu(Some(menu)).map_err(|e| e.to_string())?;
        self.replace_checks(checks);
        *contents = next;
        Ok(())
    }
}

#[tauri::command]
pub async fn tray_labels(
    app: AppHandle,
    labels: Labels,
    tray: State<'_, Tray>,
) -> Result<(), String> {
    tray.update(&app, Some(labels), None)
}

#[tauri::command]
pub async fn tray_choices(
    app: AppHandle,
    choices: Choices,
    subtitle: bool,
    tray: State<'_, Tray>,
) -> Result<(), String> {
    tray.update(&app, None, Some((choices, subtitle)))
}

fn action(app: &AppHandle, id: &str) {
    // Native restart and quit remain available even if the renderer is hidden.
    if id == "restart" {
        if let Err(error) = crate::bridge::request_restart(app) {
            crate::bridge::restart_warning(app, &error);
        }
        return;
    }
    // Native quit remains available even if the renderer failed to initialize.
    if id == "quit" {
        crate::passthrough::stop(app);
        app.exit(0);
        return;
    }
    app.state::<Tray>().restore_check(id);
    let _ = app.emit_to("main", "native", id);
}

fn toggle_overlay(app: &AppHandle) {
    let Some(main) = app.get_webview_window("main") else {
        return;
    };
    // Windows can report a minimized window as visible. On a failed query
    // favor recovery so a taskbar-hidden overlay always remains reachable.
    if matches!(
        (main.is_visible(), main.is_minimized()),
        (Ok(true), Ok(false))
    ) {
        let _ = main.minimize();
        return;
    }
    crate::passthrough::stop(app);
    let _ = main.set_ignore_cursor_events(false);
    let _ = main.show();
    let _ = main.unminimize();
    let _ = main.set_focus();
    let _ = app.emit_to("main", "native", "show");
}

pub fn install(app: &AppHandle) -> tauri::Result<()> {
    let (menu, checks) = Contents::default().build(app)?;
    app.state::<Tray>().replace_checks(checks);
    let mut tray = TrayIconBuilder::with_id("live")
        .tooltip("LiveTranslate")
        .menu(&menu)
        .show_menu_on_left_click(false)
        .on_menu_event(|app, event| action(app, event.id().as_ref()))
        .on_tray_icon_event(|tray, event| {
            if let TrayIconEvent::Click {
                button: MouseButton::Left,
                button_state: MouseButtonState::Up,
                ..
            } = event
            {
                toggle_overlay(tray.app_handle());
            }
        });
    if let Some(icon) = app.default_window_icon() {
        tray = tray.icon(icon.clone());
    }
    tray.build(app)?;
    Ok(())
}
