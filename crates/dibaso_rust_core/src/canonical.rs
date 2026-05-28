//! R03 — Canonical JSON + SHA-256 etag.
//!
//! Produces a byte-identical representation to the Python implementation
//! `json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))`.
//!
//! The cargo feature `preserve_order` on serde_json gives us BTreeMap-like
//! ordered emission; we then walk the parsed tree and re-emit deterministically.

use serde_json::Value;
use sha2::{Digest, Sha256};

/// Recursively re-serialise `input` (any valid JSON text) with sorted keys
/// and no whitespace.
pub fn canonical_json(input: &str) -> Result<String, serde_json::Error> {
    let v: Value = serde_json::from_str(input)?;
    let mut out = String::new();
    emit(&v, &mut out);
    Ok(out)
}

fn emit(v: &Value, out: &mut String) {
    match v {
        Value::Null => out.push_str("null"),
        Value::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
        Value::Number(n) => out.push_str(&n.to_string()),
        Value::String(s) => emit_string(s, out),
        Value::Array(items) => {
            out.push('[');
            for (i, item) in items.iter().enumerate() {
                if i > 0 {
                    out.push(',');
                }
                emit(item, out);
            }
            out.push(']');
        }
        Value::Object(map) => {
            out.push('{');
            let mut keys: Vec<&String> = map.keys().collect();
            keys.sort();
            for (i, k) in keys.iter().enumerate() {
                if i > 0 {
                    out.push(',');
                }
                emit_string(k, out);
                out.push(':');
                emit(&map[*k], out);
            }
            out.push('}');
        }
    }
}

fn emit_string(s: &str, out: &mut String) {
    // Use serde_json::to_string for spec-compliant escaping (\u00XX etc.).
    // Python's json with ensure_ascii=False matches serde_json default behaviour.
    let escaped = serde_json::to_string(s).unwrap_or_else(|_| "\"\"".to_string());
    out.push_str(&escaped);
}

/// Compute SHA-256 hex digest of canonical-json bytes of `input`.
pub fn etag_sha256(input: &str) -> Result<String, serde_json::Error> {
    let canon = canonical_json(input)?;
    let mut hasher = Sha256::new();
    hasher.update(canon.as_bytes());
    Ok(format!("{:x}", hasher.finalize()))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn canon_sorts_keys() {
        let out = canonical_json(r#"{"b":1,"a":2}"#).unwrap();
        assert_eq!(out, r#"{"a":2,"b":1}"#);
    }

    #[test]
    fn canon_no_whitespace() {
        let out = canonical_json(r#"{ "a" : [ 1 , 2 ] }"#).unwrap();
        assert_eq!(out, r#"{"a":[1,2]}"#);
    }

    #[test]
    fn etag_is_hex() {
        let h = etag_sha256(r#"{"a":1}"#).unwrap();
        assert_eq!(h.len(), 64);
    }
}
