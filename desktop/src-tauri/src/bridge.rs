//! The launcher is the only server. The webviews never receive its port or token.
use crate::protocol::{encode, is_restart_event, targets, MAX_FRAME, RESTART_REQUEST_ID};
use serde_json::{json, Value};
use std::{
    env,
    io::{self, BufRead, BufReader, Read, Write},
    net::{Ipv4Addr, TcpStream},
    sync::mpsc::{self, SyncSender},
    thread,
    time::Duration,
};
use tauri::{AppHandle, Emitter, Manager, State, WebviewWindow};

pub struct Bridge(SyncSender<Vec<u8>>);

pub fn connect() -> Result<TcpStream, Box<dyn std::error::Error>> {
    let port: u16 = env::var("LIVETRANSLATE_PORT")?.parse()?;
    let token = env::var("LIVETRANSLATE_TOKEN")?;
    // This runs on the initial thread before starting Tauri or the WebView2 processes.
    env::remove_var("LIVETRANSLATE_TOKEN");
    env::remove_var("LIVETRANSLATE_PORT");
    let mut stream =
        TcpStream::connect_timeout(&(Ipv4Addr::LOCALHOST, port).into(), Duration::from_secs(5))?;
    stream.set_nodelay(true)?;
    stream.set_write_timeout(Some(Duration::from_secs(10)))?;
    writeln!(stream, "{}", json!({ "token": token }))?;
    Ok(stream)
}

#[tauri::command]
pub fn request(
    window: WebviewWindow,
    bridge: State<'_, Bridge>,
    id: String,
    method: String,
    params: Value,
) -> Result<(), String> {
    if id == RESTART_REQUEST_ID {
        return Err("Reserved desktop request ID".into());
    }
    let bytes = encode(window.label(), &id, &method, &params)?;
    bridge.0.try_send(bytes).map_err(|e| e.to_string())
}

// Use the same authenticated backend queue for both restart entry points.
// No process is terminated until Python confirms that it can restart safely.
pub fn request_restart(app: &AppHandle) -> Result<(), String> {
    let bridge = app.state::<Bridge>();
    let bytes = encode("main", RESTART_REQUEST_ID, "restart", &json!({}))?;
    bridge.0.try_send(bytes).map_err(|e| e.to_string())
}

#[tauri::command]
pub fn restart_app(window: WebviewWindow) -> Result<(), String> {
    if window.label() != "main" {
        return Err("Only the overlay can request restart".into());
    }
    request_restart(window.app_handle())
}

pub fn restart_warning(app: &AppHandle, error: &str) {
    let _ = app.emit_to("main", "backend-main", json!({
        "event": "warning", "data": {"text": error}
    }));
}

// A bounded writer queue keeps the UI thread free, including during Python shutdown.
pub fn start(app: &AppHandle, mut writer: TcpStream) -> io::Result<Bridge> {
    let reader = writer.try_clone()?;
    let (tx, rx) = mpsc::sync_channel::<Vec<u8>>(64);
    let handle = app.clone();
    thread::Builder::new()
        .name("backend-send".into())
        .spawn(move || {
            for bytes in rx {
                if writer.write_all(&bytes).is_err() {
                    crate::passthrough::stop(&handle);
                    handle.exit(1);
                    break;
                }
            }
        })?;
    let handle = app.clone();
    thread::Builder::new()
        .name("backend-recv".into())
        .spawn(move || {
            let result = read_frames(&handle, reader);
            // Never leave a headless tray icon when the parent closes or crashes.
            crate::passthrough::stop(&handle);
            handle.exit(i32::from(result.is_err()));
        })?;
    Ok(Bridge(tx))
}

fn read_frames(app: &AppHandle, stream: TcpStream) -> io::Result<()> {
    let mut reader = BufReader::new(stream);
    let mut line = Vec::with_capacity(8192);
    loop {
        line.clear();
        if line.capacity() > 256 * 1024 {
            line.shrink_to(8192); // release large one-off background images
        }
        if reader
            .by_ref()
            .take(MAX_FRAME)
            .read_until(b'\n', &mut line)?
            == 0
        {
            return Ok(());
        }
        if !line.ends_with(b"\n") {
            return Err(io::Error::new(
                io::ErrorKind::InvalidData,
                "Incomplete backend message",
            ));
        }
        let msg: Value = serde_json::from_slice(&line)?;
        // Acknowledged restart events are handled by the native shell, even
        // when the overlay webview is hidden or unresponsive. The reader's
        // normal exit path closes Tauri and lets Python drain its workers.
        if is_restart_event(&msg) {
            return Ok(());
        }
        if msg["id"].as_str() == Some(RESTART_REQUEST_ID) {
            if let Some(error) = msg["error"].as_str() {
                restart_warning(app, error);
            }
            continue;
        }
        // Scope both the target AND the event name. Tauri's unscoped listen()
        // would otherwise also observe events targeted at a different window.
        for &label in targets(&msg) {
            let _ = app.emit_to(label, &format!("backend-{label}"), &msg);
        }
    }
}
