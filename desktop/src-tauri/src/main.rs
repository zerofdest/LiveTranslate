#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

mod bridge;
mod passthrough;
mod protocol;
mod tray;
mod windows;

use tauri::{AppHandle, Manager, WindowEvent};

#[tauri::command]
fn exit_app(app: AppHandle) {
    passthrough::stop(&app);
    app.exit(0);
}

fn main() {
    if let Err(error) = run() {
        eprintln!("LiveTranslate desktop: {error}");
        std::process::exit(1);
    }
}

fn run() -> Result<(), Box<dyn std::error::Error>> {
    let setup = std::env::var("LIVETRANSLATE_SETUP").as_deref() == Ok("1");
    let connection = bridge::connect()?;
    tauri::Builder::default()
        .plugin(tauri_plugin_dialog::init())
        .invoke_handler(tauri::generate_handler![
            bridge::request,
            passthrough::overlay_through,
            windows::open_window,
            windows::export_text,
            tray::tray_labels,
            tray::tray_choices,
            exit_app
        ])
        .setup(move |app| {
            app.manage(passthrough::Passthrough::default());
            app.manage(bridge::start(app.handle(), connection)?);
            app.manage(tray::Tray::default());
            if !setup {
                tray::install(app.handle())?;
            }
            windows::create_main(app.handle(), setup)?;
            Ok(())
        })
        .on_window_event(move |window, event| {
            if let WindowEvent::CloseRequested { api, .. } = event {
                if !setup {
                    api.prevent_close();
                    windows::hide(window);
                }
            }
        })
        .run(tauri::generate_context!())?;
    Ok(())
}
