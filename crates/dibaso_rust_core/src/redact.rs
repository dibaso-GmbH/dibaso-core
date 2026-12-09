//! Masks values under sensitive keys in a JSON payload, mirroring `dibaso_common.observability.redaction.redact_value`.

use serde_json::Value;

fn mask(value: Value, mode: &str, preview: usize) -> Value {
    if mode == "drop" {
        return Value::String("[REDACTED]".to_string());
    }
    let text = match value {
        Value::String(s) => s,
        Value::Bool(b) => if b { "True" } else { "False" }.to_string(),
        other => other.to_string(),
    };
    let len = text.chars().count();
    if len <= preview {
        return Value::String("*".repeat(len));
    }
    let head: String = text.chars().take(preview).collect();
    Value::String(format!("{head}…{}", "*".repeat((len - preview).max(4))))
}

fn redact(value: Value, sensitive: &[String], mode: &str, preview: usize) -> Value {
    match value {
        Value::Object(map) => Value::Object(
            map.into_iter()
                .map(|(key, v)| {
                    let v = if !v.is_null() && sensitive.contains(&key.to_ascii_lowercase()) {
                        mask(v, mode, preview)
                    } else {
                        redact(v, sensitive, mode, preview)
                    };
                    (key, v)
                })
                .collect(),
        ),
        Value::Array(items) => Value::Array(
            items
                .into_iter()
                .map(|v| redact(v, sensitive, mode, preview))
                .collect(),
        ),
        other => other,
    }
}

/// `sensitive_keys` are lower-case; mode `drop` replaces values with `[REDACTED]`, anything else masks after `preview` chars.
pub fn redact_json(
    payload: &str,
    sensitive_keys: &[String],
    mode: &str,
    preview: usize,
) -> Result<String, serde_json::Error> {
    serde_json::to_string(&redact(
        serde_json::from_str(payload)?,
        sensitive_keys,
        mode,
        preview,
    ))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn masks_only_sensitive_keys_at_any_depth() {
        let keys = ["password".to_string()];
        let payload = r#"{"Password":"hunter2hunter","name":"jane","list":[{"password":null},{"password":12}]}"#;
        assert_eq!(
            redact_json(payload, &keys, "mask", 4).unwrap(),
            r#"{"Password":"hunt…*********","name":"jane","list":[{"password":null},{"password":"**"}]}"#
        );
        assert_eq!(
            redact_json(r#"{"password":[1]}"#, &keys, "drop", 4).unwrap(),
            r#"{"password":"[REDACTED]"}"#
        );
    }

    #[test]
    fn masks_numbers_and_booleans_as_python_str_does() {
        let keys = ["token".to_string()];
        for (value, masked) in [
            ("false", "\"Fals…****\""),
            ("true", "\"****\""),
            ("1e-07", "\"1e-0…****\""),
            ("18446744073709551616", "\"1844…****************\""),
        ] {
            assert_eq!(
                redact_json(&format!(r#"{{"token":{value}}}"#), &keys, "mask", 4).unwrap(),
                format!(r#"{{"token":{masked}}}"#),
                "{value}"
            );
        }
    }
}
