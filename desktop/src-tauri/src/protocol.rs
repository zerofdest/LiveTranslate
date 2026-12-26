//! JSON Lines shared with livetranslate.desktop.host. Limit both directions.
use serde_json::{json, Value};

pub const MAX_FRAME: u64 = 16 * 1024 * 1024;

pub fn encode(label: &str, id: &str, method: &str, params: &Value) -> Result<Vec<u8>, String> {
    if !params.is_object() || id.len() > 100 {
        return Err("Invalid desktop request".into());
    }
    if !id.starts_with(&format!("{}-", label)) {
        return Err("Request ID does not match this window".into());
    }
    if label == "subtitle" && !matches!(method, "subtitleState" | "background") {
        return Err("Unsupported subtitle request".into());
    }
    let mut bytes = serde_json::to_vec(&json!({ "id": id, "method": method, "params": params }))
        .map_err(|e| e.to_string())?;
    bytes.push(b'\n');
    if bytes.len() > MAX_FRAME as usize {
        return Err("Desktop request exceeds limit".into());
    }
    Ok(bytes)
}

pub fn targets(msg: &Value) -> &'static [&'static str] {
    if let Some(id) = msg["id"].as_str() {
        return match id.split_once('-') {
            Some(("main", _)) => &["main"],
            Some(("settings", _)) => &["settings"],
            Some(("subtitle", _)) => &["subtitle"],
            _ => &[],
        };
    }
    match msg["event"].as_str() {
        Some("subtitle") => &["subtitle"],
        Some("settings" | "shutdown" | "clear") => &["main", "settings", "subtitle"],
        Some(
            "message" | "translation" | "diagnostics" | "status" | "stats" | "resources" | "log"
            | "monitor" | "warning" | "deviceError",
        ) => &["main"],
        Some(_) => &["main", "settings"],
        None => &[],
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn framing_preserves_text() {
        let params = json!({"value":"字幕\nsecond line"});
        let bytes = encode("settings", "settings-abc", "commit", &params).unwrap();
        assert_eq!(bytes.iter().filter(|&&byte| byte == b'\n').count(), 1);
        let reply: Value = serde_json::from_slice(&bytes).unwrap();
        assert_eq!(reply["params"], params);
        assert_eq!(reply["id"], "settings-abc");
    }

    #[test]
    fn reject_wrong_window_and_unsupported_calls() {
        assert!(encode("main", "settings-abc", "bootstrap", &json!({})).is_err());
        assert!(encode("subtitle", "subtitle-abc", "commit", &json!({})).is_err());
        assert!(encode("subtitle", "subtitle-abc", "background", &json!({})).is_ok());
        assert!(encode("main", "main-abc", "ready", &Value::Null).is_err());
    }

    #[test]
    fn requests_are_isolated() {
        for name in ["main", "settings", "subtitle"] {
            assert_eq!(targets(&json!({"id":format!("{name}-1-2")})), &[name]);
        }
        assert!(targets(&json!({"id":"unknown-1"})).is_empty());
        assert_eq!(targets(&json!({"event":"monitor"})), &["main"]);
        assert_eq!(targets(&json!({"event":"deviceError"})), &["main"]);
        assert_eq!(targets(&json!({"event":"subtitle"})), &["subtitle"]);
    }
}
