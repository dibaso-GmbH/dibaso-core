//! Canonical JSON and its SHA-256 etag, byte-identical to Python `json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"))`.

use serde_json::Value;
use sha2::{Digest, Sha256};

pub fn canonical_json(input: &str) -> Result<String, serde_json::Error> {
    let mut value: Value = serde_json::from_str(input)?;
    value.sort_all_objects();
    serde_json::to_string(&value)
}

pub fn etag_sha256(input: &str) -> Result<String, serde_json::Error> {
    Ok(format!("{:x}", Sha256::digest(canonical_json(input)?)))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn sorts_nested_keys_without_whitespace() {
        let out = canonical_json(r#"{ "b" : [ {"y":1,"x":"ü"} ], "a" : null }"#).unwrap();
        assert_eq!(out, r#"{"a":null,"b":[{"x":"ü","y":1}]}"#);
        assert_eq!(
            etag_sha256(r#"{"b":1,"a":2}"#).unwrap(),
            etag_sha256(r#"{"a":2,"b":1}"#).unwrap()
        );
    }
}
