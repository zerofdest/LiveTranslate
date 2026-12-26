use tauri::{
    webview::NewWindowResponse, AppHandle, Emitter, Manager, WebviewUrl, WebviewWindow,
    WebviewWindowBuilder, Window, Wry,
};

fn builder<'a>(app: &'a AppHandle, label: &str) -> WebviewWindowBuilder<'a, Wry, AppHandle> {
    WebviewWindowBuilder::new(app, label, WebviewUrl::App("index.html".into()))
        .on_navigation(|url| {
            matches!(
                (url.scheme(), url.host_str()),
                ("http" | "https", Some("tauri.localhost")) | ("tauri", Some("localhost"))
            )
        })
        .on_new_window(|_, _| NewWindowResponse::Deny)
        .disable_drag_drop_handler()
        .browser_accelerator_keys(false)
        .general_autofill_enabled(false)
        .center()
        .prevent_overflow()
}

fn editor<'a>(app: &'a AppHandle, label: &str) -> WebviewWindowBuilder<'a, Wry, AppHandle> {
    builder(app, label)
        .theme(Some(tauri::Theme::Dark))
        .background_color(tauri::window::Color(16, 20, 27, 255))
        .inner_size(1040.0, 740.0)
        .min_inner_size(620.0, 430.0)
}

pub fn create_main(app: &AppHandle, setup: bool) -> tauri::Result<WebviewWindow> {
    if setup {
        return editor(app, "main").title("LiveTranslate").build();
    }
    builder(app, "main")
        .title("LiveTranslate")
        .inner_size(620.0, 500.0)
        .maximizable(false)
        .min_inner_size(390.0, 260.0)
        .decorations(false)
        .transparent(true)
        .shadow(false)
        .always_on_top(true)
        .skip_taskbar(true)
        .build()
}

// WebView2 window creation must run outside a synchronous invoke handler.
#[tauri::command]
pub async fn open_window(window: WebviewWindow, label: String) -> Result<(), String> {
    if window.label() != "main" || !matches!(label.as_str(), "settings" | "subtitle") {
        return Err("Invalid window request".into());
    }
    show(window.app_handle(), &label).map_err(|e| e.to_string())
}

fn show(app: &AppHandle, label: &str) -> tauri::Result<()> {
    if let Some(window) = app.get_webview_window(label) {
        if label == "settings" && !window.is_visible()? {
            app.emit_to("settings", "native", "open-settings")?;
        }
        if label == "settings" {
            window.set_always_on_top(false)?;
        }
        window.show()?;
        if label == "settings" {
            window.unminimize()?;
            window.set_focus()?;
        }
        return Ok(());
    }
    if label == "settings" {
        editor(app, label)
            .title("LiveTranslate · Settings")
            .always_on_top(false)
            .build()?;
    } else {
        builder(app, label)
            .title("LiveTranslate Subtitle")
            .inner_size(1200.0, 180.0)
            .decorations(false)
            .transparent(true)
            .shadow(false)
            .resizable(false)
            .skip_taskbar(true)
            .always_on_top(true)
            .focused(false)
            .build()?;
    }
    Ok(())
}

pub fn hide(window: &Window) {
    if window.label() == "settings" {
        let _ = window.emit_to("settings", "native", "close-settings");
    } else if window.label() == "subtitle" {
        let _ = window.emit_to("main", "native", "close-subtitle");
    }
    let _ = window.hide();
}
