//! Keep a native route back to the overlay even with click-through and taskbar hiding.
use serde_json::Value;
use std::{collections::HashMap, sync::Mutex};
use tauri::{
    menu::{Menu, MenuItem, PredefinedMenuItem, Submenu},
    tray::{MouseButton, MouseButtonState, TrayIconBuilder, TrayIconEvent},
    AppHandle, Emitter, Manager, State, Wry,
};

type Labels = HashMap<String, String>;
type Choices = HashMap<String, Vec<(Value, String)>>;

#[derive(Default)]
struct Contents {
    labels: Labels,
    choices: Choices,
}

#[derive(Default)]
pub struct Tray(Mutex<Contents>);

impl Contents {
    fn label(&self, key: &str, default: &str) -> String {
        self.labels
            .get(key)
            .map(String::as_str)
            .unwrap_or(default)
            .replace('&', "&&")
    }

    fn build(&self, app: &AppHandle) -> tauri::Result<Menu<Wry>> {
        let menu = Menu::new(app)?;
        let item = |id: &str, fallback: &str| {
            MenuItem::with_id(app, id, self.label(id, fallback), true, None::<&str>)
        };
        let separator = || menu.append(&PredefinedMenuItem::separator(app)?);
        menu.append(&item("show", "Show overlay and unlock")?)?;
        menu.append(&item("hide", "Hide overlay")?)?;
        menu.append(&item("settings", "Settings")?)?;
        menu.append(&item("logs", "Logs")?)?;
        menu.append(&item("subtitle", "Subtitle window")?)?;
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
            for (value, name) in options {
                let value = match value {
                    Value::String(s) => s.clone(),
                    Value::Number(n) => n.to_string(),
                    _ => continue,
                };
                group.append(&MenuItem::with_id(
                    app,
                    format!("{key}:{value}"),
                    name.replace('&', "&&"),
                    true,
                    None::<&str>,
                )?)?;
            }
            menu.append(&group)?;
        }
        menu.append(&item("glossary", "Use glossary")?)?;
        separator()?;
        for (key, fallback) in [
            ("pin", "Always on top"),
            ("through", "Overlay click-through"),
            ("subthrough", "Subtitle click-through"),
            ("scroll", "Auto-scroll"),
            ("taskbar", "Show in taskbar"),
        ] {
            menu.append(&item(key, fallback)?)?;
        }
        let export = Submenu::new(app, self.label("export", "Export"), true)?;
        export.append(&item("original", "Original")?)?;
        export.append(&item("translation", "Translation")?)?;
        export.append(&item("both", "Both")?)?;
        menu.append(&export)?;
        menu.append(&item("clear", "Clear captions")?)?;
        separator()?;
        menu.append(&item("quit", "Quit")?)?;
        Ok(menu)
    }
}

impl Tray {
    fn update(
        &self,
        app: &AppHandle,
        labels: Option<Labels>,
        choices: Option<Choices>,
    ) -> Result<(), String> {
        let Some(icon) = app.tray_by_id("live") else {
            return Ok(());
        };
        let mut contents = self.0.lock().map_err(|e| e.to_string())?;
        if labels.as_ref().is_none_or(|v| *v == contents.labels)
            && choices.as_ref().is_none_or(|v| *v == contents.choices)
        {
            return Ok(());
        }
        if let Some(new) = labels {
            contents.labels = new;
        }
        if let Some(new) = choices {
            contents.choices = new;
        }
        let menu = contents.build(app).map_err(|e| e.to_string())?;
        icon.set_menu(Some(menu)).map_err(|e| e.to_string())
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
    tray: State<'_, Tray>,
) -> Result<(), String> {
    tray.update(&app, None, Some(choices))
}

fn action(app: &AppHandle, id: &str) {
    if matches!(id, "show" | "quit") {
        crate::passthrough::stop(app);
    }
    // Native quit remains available even if the renderer failed to initialize.
    if id == "quit" {
        app.exit(0);
        return;
    }
    if id == "show" {
        if let Some(main) = app.get_webview_window("main") {
            let _ = main.set_ignore_cursor_events(false);
            let _ = main.show();
            let _ = main.unminimize();
            let _ = main.set_focus();
        }
    }
    let _ = app.emit_to("main", "native", id);
}

pub fn install(app: &AppHandle) -> tauri::Result<()> {
    let menu = Contents::default().build(app)?;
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
                action(tray.app_handle(), "show");
            }
        });
    if let Some(icon) = app.default_window_icon() {
        tray = tray.icon(icon.clone());
    }
    tray.build(app)?;
    Ok(())
}
