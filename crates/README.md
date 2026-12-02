# Rust workspace

**Audience:** humans and AI agents
**Last reviewed:** 2026-05-28

## Purpose

This directory contains the Rust workspace used for framework hot paths and Python bindings.

## Structure

- `dibaso_rust_core/` — pure Rust core logic (hashing, validation, performance-critical operations)
- Python bindings live separately under `libs/dibaso_rust_bindings/`

## Shipped Rust modules (PyO3 surface)

| Module (Python) | Rust source | Purpose | Status |
|---|---|---|---|
| `dibaso_rust.format_json_log_record` | `logging.rs` | Structured-log JSON formatter | R10 shipped (~4x) |
| `dibaso_rust.normalize_contact` | `lib.rs` | Master-data contact normalisation | shipped |
| `dibaso_rust.encode_{soundex,metaphone,cologne}` + `batch_encode_phonetic` | `phonetic.rs` | Phonetic encoders | R01 shipped |
| `dibaso_rust.{levenshtein,jaro_winkler,score_candidates,top_k_candidates}` | `matching.rs` | Fuzzy matching primitives | R02 shipped |
| `dibaso_rust.{canonical_json,etag_sha256}` | `canonical.rs` | Canonical-JSON + SHA-256 etag | R03 shipped |
| `dibaso_rust.sandbox_scan_source` | `sandbox.rs` | Deterministic-zone sandbox scanner | R05 shipped |
| `dibaso_rust.redact_json` | `redact.rs` | Sensitive-key redaction pipeline | R06 shipped |
| `dibaso_rust.project_workflow_events` | `workflow_projection.rs` | Workflow event-stream fold | R09 shipped |

Roadmap and rejected candidates (closed 2026-05-28): see [`_devel/archive/150_rust_optimisation_plan.yaml`](../_devel/archive/150_rust_optimisation_plan.yaml).
R09 design + rejection verdict: [`_devel/archive/151_R09_workflow_event_projection_plan.yaml`](../_devel/archive/151_R09_workflow_event_projection_plan.yaml).


## Current phase relevance

The Rust workspace is **active and current**. It provides production-ready hot-path implementations that are consumed by the Python backend via bindings. This is not experimental — the Rust core is integrated into the build and test pipeline.

## Design rule

Keep pure Rust logic independent of Python packaging concerns where possible. Bindings should remain thin.

## Building

The crates belong to the single Cargo workspace in the repository root (`Cargo.toml`, `Cargo.lock`), together with the Python bindings.

```bash
# Build the Rust workspace (from the repository root)
cargo build

# Run Rust tests
cargo test -p dibaso_rust_core
```

## Related docs

- [crates/dibaso_rust_core/README.md](dibaso_rust_core/README.md)
- [libs/dibaso_rust_bindings/README.md](../libs/dibaso_rust_bindings/README.md)
- [docker/python/README.md](../docker/python/README.md)
