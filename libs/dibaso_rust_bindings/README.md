# dibaso_rust_bindings

**Audience:** humans and AI agents  
**Last reviewed:** 2026-05-28

## Purpose
`dibaso_rust_bindings` is the Python-facing binding layer for Rust code used by the framework.

## Responsibilities
- expose selected Rust functions to Python through PyO3
- keep the FFI boundary isolated from pure Rust core crates
- make hot-path or crypto-like functionality available to Python services

## Rules
- keep the binding surface intentionally small
- do not duplicate business logic in Python and Rust
- document any free-threading/GIL assumptions clearly

## Exposed surface (current)

Logging:
- `format_json_log_record(...)` — JSON log emission (R10)

Domain helpers:
- `normalize_contact(...)` — master-data contact normalisation
- `sum_squares(n)` — reference example

Phonetic (R01):
- `encode_soundex(s)`, `encode_metaphone(s)`, `encode_cologne(s)`
- `batch_encode_phonetic(items, algo)`

Matching (R02):
- `levenshtein(a, b)`, `jaro_winkler(a, b)`, `levenshtein_similarity(a, b)`
- `score_candidates(query, candidates, algo)`, `top_k_candidates(query, candidates, algo, k)`

Canonical JSON / etag (R03):
- `canonical_json(json_text)`, `etag_sha256(json_text)`

Sandbox scanner (R05):
- `sandbox_scan_source(source, imports, call_suffixes, builtins)`

Redaction (R06):
- `redact_json(payload, sensitive_keys, mode, preview_chars)`

Workflow projection (R09):
- `project_workflow_events(events_json)` — deterministic event-fold

Parity tests for every binding live in [`tests/unit/test_rust_bindings_parity.py`](../../tests/unit/test_rust_bindings_parity.py).


## Related docs
- `crates/dibaso_rust_core/README.md`
- `libs/dibaso_rust_bindings/AGENT_CHECKLIST.md`
- `docker/python/BUILD_MATRIX.md`
