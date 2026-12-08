//! R05 — Deterministic-zone sandbox scanner.
//!
//! Fast regex-based first-pass detector for sandbox violations. Parity with
//! the Python AST scan is verified by `tests/unit/test_runtime_deterministic_zone_lint.py`
//! plus the per-binding parity tests.
//!
//! Because the inputs are small, controlled files in the deterministic zone,
//! a regex approach is far faster than building a full AST while still
//! catching every pattern the Python scanner cares about (forbidden imports,
//! forbidden attribute call chains, forbidden builtins).

use once_cell::sync::Lazy;
use regex::Regex;
use serde::Serialize;

#[derive(Debug, Serialize, Clone)]
pub struct SandboxViolation {
    pub line: usize,
    pub col: usize,
    pub rule: String,
    pub detail: String,
}

static IMPORT_RE: Lazy<Regex> = Lazy::new(|| {
    Regex::new(r"^\s*(?:import\s+([\w.]+(?:\s+as\s+\w+)?(?:\s*,\s*[\w.]+(?:\s+as\s+\w+)?)*)|from\s+([\w.]+)\s+import)")
        .unwrap()
});
static MODULE_RE: Lazy<Regex> = Lazy::new(|| Regex::new(r"(?:^|,)\s*([\w.]+)").unwrap());

/// Scan `source` for violations. The caller passes the same configuration
/// the Python implementation uses.
pub fn scan_source(
    source: &str,
    forbidden_imports: &[String],
    forbidden_call_suffixes: &[Vec<String>],
    forbidden_builtins: &[String],
) -> Vec<SandboxViolation> {
    let mut out = Vec::new();

    for (idx, line) in source.lines().enumerate() {
        let lineno = idx + 1;
        // Skip blank + comment-only lines.
        let trimmed = line.trim_start();
        if trimmed.is_empty() || trimmed.starts_with('#') {
            continue;
        }

        // Imports
        if let Some(group) = IMPORT_RE.captures(line).and_then(|caps| caps.get(1).or_else(|| caps.get(2))) {
            for module in MODULE_RE.captures_iter(group.as_str()).filter_map(|caps| caps.get(1)) {
                let mod_name = module.as_str();
                let root = mod_name.split('.').next().unwrap_or(mod_name);
                if forbidden_imports.iter().any(|f| f == mod_name || f == root) {
                    out.push(SandboxViolation {
                        line: lineno,
                        col: group.start() + module.start(),
                        rule: "forbidden-import".into(),
                        detail: format!("import {mod_name}"),
                    });
                }
            }
        }

        // Forbidden call suffixes (e.g. ("datetime", "now") -> "datetime.now(")
        for suffix in forbidden_call_suffixes {
            if suffix.is_empty() {
                continue;
            }
            let needle = format!("{}(", suffix.join("."));
            if let Some(col) = line.find(&needle) {
                out.push(SandboxViolation {
                    line: lineno,
                    col,
                    rule: "forbidden-call".into(),
                    detail: suffix.join("."),
                });
            }
        }

        // Forbidden builtins as bare calls
        for b in forbidden_builtins {
            let needle = format!("{b}(");
            // Avoid matching e.g. "reopen(" by requiring start/word boundary
            let mut search_start = 0;
            while let Some(rel) = line[search_start..].find(&needle) {
                let abs = search_start + rel;
                let prev = if abs == 0 {
                    None
                } else {
                    line.as_bytes().get(abs - 1).copied()
                };
                let prev_is_word = prev
                    .map(|c| c.is_ascii_alphanumeric() || c == b'_' || c == b'.')
                    .unwrap_or(false);
                if !prev_is_word {
                    out.push(SandboxViolation {
                        line: lineno,
                        col: abs,
                        rule: "forbidden-builtin".into(),
                        detail: format!("{b}(...)"),
                    });
                }
                search_start = abs + needle.len();
            }
        }
    }

    out
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn finds_forbidden_import() {
        let src = "import random\nprint('ok')";
        let v = scan_source(
            src,
            &["random".into()],
            &[],
            &[],
        );
        assert_eq!(v.len(), 1);
        assert_eq!(v[0].rule, "forbidden-import");
    }

    #[test]
    fn finds_forbidden_call() {
        let src = "x = datetime.now()";
        let v = scan_source(
            src,
            &[],
            &[vec!["datetime".into(), "now".into()]],
            &[],
        );
        assert_eq!(v.len(), 1);
    }

    #[test]
    fn finds_forbidden_builtin() {
        let src = "f = open('x')";
        let v = scan_source(src, &[], &[], &["open".into()]);
        assert_eq!(v.len(), 1);
    }

    #[test]
    fn finds_every_module_of_a_multi_import() {
        let v = scan_source("import os, random as r", &["random".into()], &[], &[]);
        assert_eq!((v.len(), v[0].col, v[0].detail.as_str()), (1, 11, "import random"));
    }

    #[test]
    fn word_boundary_for_builtin() {
        let src = "x = reopen('x')";
        let v = scan_source(src, &[], &[], &["open".into()]);
        assert_eq!(v.len(), 0);
    }
}
