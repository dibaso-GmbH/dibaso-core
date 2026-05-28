//! R06 — Redaction pipeline.
//!
//! Walks a JSON tree and masks values whose key matches a sensitive-key set.
//! Designed for exact byte-parity with the Python implementation in
//! `dibaso_common.observability.redaction`.

use serde_json::Value;

/// Mode: "mask" (default) or "drop".
fn mask_text(value: &str, preview: usize) -> String {
    let len = value.chars().count();
    if len <= preview {
        return "*".repeat(len);
    }
    let head: String = value.chars().take(preview).collect();
    // tail length: max(4, len - preview)
    let tail_len = std::cmp::max(4, len.saturating_sub(preview));
    format!("{head}…{}", "*".repeat(tail_len))
}

fn redact_value(key: Option<&str>, v: &Value, sensitive: &[String], mode: &str, preview: usize) -> Value {
    if let Some(k) = key {
        let k_lower = k.to_ascii_lowercase();
        if sensitive.iter().any(|s| *s == k_lower) {
            if v.is_null() {
                return Value::Null;
            }
            if mode == "drop" {
                return Value::String("[REDACTED]".to_string());
            }
            let as_text = match v {
                Value::String(s) => s.clone(),
                other => other.to_string(),
            };
            return Value::String(mask_text(&as_text, preview));
        }
    }
    match v {
        Value::Object(map) => {
            let mut out = serde_json::Map::with_capacity(map.len());
            for (k, vv) in map.iter() {
                out.insert(k.clone(), redact_value(Some(k), vv, sensitive, mode, preview));
            }
            Value::Object(out)
        }
        Value::Array(items) => Value::Array(
            items
                .iter()
                .map(|i| redact_value(None, i, sensitive, mode, preview))
                .collect(),
        ),
        _ => v.clone(),
    }
}

/// Redact a JSON-encoded payload. Returns a JSON string.
pub fn redact_json(payload: &str, sensitive_keys: &[String], mode: &str, preview: usize) -> Result<String, serde_json::Error> {
    let v: Value = serde_json::from_str(payload)?;
    let red = redact_value(None, &v, sensitive_keys, mode, preview);
    serde_json::to_string(&red)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn masks_sensitive_keys() {
        let out = redact_json(
            r#"{"password":"hunter2hunter","name":"jane"}"#,
            &["password".into()],
            "mask",
            4,
        )
        .unwrap();
        assert!(out.contains("\"name\":\"jane\""));
        assert!(!out.contains("hunter2hunter"));
    }
}
