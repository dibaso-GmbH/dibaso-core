//! Line-based first pass for deterministic-zone violations (forbidden imports, call chains, builtins); the AST scan in `dibaso_workflows._sandbox_check` stays the source of truth.

use regex::Regex;
use std::sync::LazyLock;

pub struct SandboxViolation {
    pub line: usize,
    pub col: usize,
    pub rule: &'static str,
    pub detail: String,
}

static IMPORT_RE: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(r"^\s*(?:import\s+([\w.]+(?:\s+as\s+\w+)?(?:\s*,\s*[\w.]+(?:\s+as\s+\w+)?)*)|from\s+([\w.]+)\s+import)")
        .unwrap()
});
static MODULE_RE: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"(?:^|,)\s*([\w.]+)").unwrap());

/// `forbidden_call_suffixes` are attribute chains such as `["datetime", "now"]`; comment lines are skipped.
pub fn scan_source(
    source: &str,
    forbidden_imports: &[String],
    forbidden_call_suffixes: &[Vec<String>],
    forbidden_builtins: &[String],
) -> Vec<SandboxViolation> {
    let mut out = Vec::new();
    for (line, text) in source.lines().enumerate().map(|(i, text)| (i + 1, text)) {
        let trimmed = text.trim_start();
        if trimmed.is_empty() || trimmed.starts_with('#') {
            continue;
        }
        if let Some(group) = IMPORT_RE
            .captures(text)
            .and_then(|caps| caps.get(1).or_else(|| caps.get(2)))
        {
            for module in MODULE_RE
                .captures_iter(group.as_str())
                .filter_map(|caps| caps.get(1))
            {
                let name = module.as_str();
                let root = name.split('.').next().unwrap_or(name);
                if forbidden_imports.iter().any(|f| f == name || f == root) {
                    out.push(SandboxViolation {
                        line,
                        col: group.start() + module.start(),
                        rule: "forbidden-import",
                        detail: format!("import {name}"),
                    });
                }
            }
        }
        for suffix in forbidden_call_suffixes.iter().filter(|s| !s.is_empty()) {
            let chain = suffix.join(".");
            if let Some(col) = text.find(&format!("{chain}(")) {
                out.push(SandboxViolation {
                    line,
                    col,
                    rule: "forbidden-call",
                    detail: chain,
                });
            }
        }
        for builtin in forbidden_builtins {
            for (col, _) in text.match_indices(&format!("{builtin}(")) {
                let attached = text[..col]
                    .bytes()
                    .last()
                    .is_some_and(|c| c.is_ascii_alphanumeric() || c == b'_' || c == b'.');
                if !attached {
                    out.push(SandboxViolation {
                        line,
                        col,
                        rule: "forbidden-builtin",
                        detail: format!("{builtin}(...)"),
                    });
                }
            }
        }
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    fn rules(source: &str) -> Vec<(usize, &'static str, String)> {
        let calls = [vec!["datetime".to_string(), "now".to_string()], vec![]];
        scan_source(source, &["random".into()], &calls, &["open".into()])
            .into_iter()
            .map(|v| (v.col, v.rule, v.detail))
            .collect()
    }

    #[test]
    fn flags_imports_calls_and_bare_builtins() {
        assert_eq!(
            rules("import os, random as r"),
            [(11, "forbidden-import", "import random".into())]
        );
        assert_eq!(
            rules("from random.x import y"),
            [(5, "forbidden-import", "import random.x".into())]
        );
        assert_eq!(
            rules("x = datetime.now()"),
            [(4, "forbidden-call", "datetime.now".into())]
        );
        assert_eq!(
            rules("open(a); f.open(b); reopen(c); (open(d))"),
            [
                (0, "forbidden-builtin", "open(...)".into()),
                (32, "forbidden-builtin", "open(...)".into()),
            ]
        );
        assert!(rules("  # import random").is_empty());
    }
}
