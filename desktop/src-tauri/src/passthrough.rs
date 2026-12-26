//! Preserve the overlay header as an interactive area. No webview polling and
//! no permanently active timer when click-through is disabled.
use std::{
    sync::{
        atomic::{AtomicU64, Ordering},
        Arc, Mutex,
    },
    thread,
    time::Duration,
};
use tauri::{AppHandle, Manager, State, WebviewWindow};

#[derive(Default)]
pub struct Passthrough(Mutex<Option<Arc<AtomicU64>>>);

pub fn stop(app: &AppHandle) {
    if let Some(state) = app.try_state::<Passthrough>() {
        if let Some(active) = state.0.lock().unwrap().take() {
            active.store(0, Ordering::Release);
        }
    }
}

#[tauri::command]
pub fn overlay_through(
    window: WebviewWindow,
    state: State<'_, Passthrough>,
    enabled: bool,
    header: f64,
) -> Result<(), String> {
    if window.label() != "main" {
        return Err("Only the overlay supports header click-through".into());
    }
    if !enabled {
        stop(window.app_handle());
        return window
            .set_ignore_cursor_events(false)
            .map_err(|e| e.to_string());
    }
    if !header.is_finite() || header < 0.0 {
        return Err("Invalid header size".into());
    }
    // The stored value is a logical pixel height rounded up. Zero means cancelled.
    let height = header.ceil().max(1.0) as u64;
    let mut worker = state.0.lock().unwrap();
    if let Some(active) = worker.as_ref() {
        active.store(height, Ordering::Release);
    } else {
        let active = Arc::new(AtomicU64::new(height));
        let control = active.clone();
        thread::Builder::new()
            .name("overlay-hit-test".into())
            .spawn(move || monitor(window, control))
            .map_err(|e| e.to_string())?;
        *worker = Some(active);
    }
    Ok(())
}

fn over_header(window: &WebviewWindow, height: u64) -> tauri::Result<bool> {
    let cursor = window.cursor_position()?;
    let pos = window.outer_position()?;
    let y = cursor.y - f64::from(pos.y);
    if y < 0.0 || y >= height as f64 * window.scale_factor()? {
        return Ok(false);
    }
    let x = cursor.x - f64::from(pos.x);
    Ok(x >= 0.0 && x < f64::from(window.outer_size()?.width))
}

fn monitor(window: WebviewWindow, active: Arc<AtomicU64>) {
    let mut previous = None;
    loop {
        let height = active.load(Ordering::Acquire);
        if height == 0 {
            return;
        }
        if window.is_visible().unwrap_or(false) {
            // On a failed cursor query retain an interactive window.
            let ignore = !over_header(&window, height).unwrap_or(true);
            if previous != Some(ignore) {
                let control = active.clone();
                let overlay = window.clone();
                let queued = window.run_on_main_thread(move || {
                    // An old worker must never lock the overlay again after tray recovery.
                    if control.load(Ordering::Acquire) != 0 {
                        let _ = overlay.set_ignore_cursor_events(ignore);
                    }
                });
                if queued.is_err() {
                    return;
                }
                previous = Some(ignore);
            }
        }
        thread::sleep(Duration::from_millis(70));
    }
}
