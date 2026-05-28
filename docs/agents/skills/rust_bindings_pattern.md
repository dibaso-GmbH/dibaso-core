# Rust Bindings — Pattern Skill

**Audience:** AI agents working in `dibaso-core`.
**Last reviewed:** 2026-05-28

## When to use the Rust bindings

Reach for `dibaso_rust` (the PyO3 extension built from
[libs/dibaso_rust_bindings](../../../libs/dibaso_rust_bindings)) whenever
all three of the following hold:

1. The work is **CPU-bound** (not I/O-bound).
2. It runs on a **hot path** (per-request, per-row, per-log-emission).
3. The Python implementation can be expressed as a pure function over
   strings, numbers, or JSON-shaped data.

If any of those is false, stay in Python.

## Available functions

| Capability | Python facade | Bindings |
|---|---|---|
| Phonetic encoding | `dibaso_common.phonetic` | `encode_soundex`, `encode_metaphone`, `encode_cologne`, `batch_encode_phonetic` |
| Fuzzy matching | `dibaso_common.matching` | `levenshtein`, `jaro_winkler`, `levenshtein_similarity`, `score_candidates`, `top_k_candidates` |
| Canonical JSON / etag | `dibaso_ui_runtime.etag` | `canonical_json`, `etag_sha256` |
| Redaction | `dibaso_common.observability.redaction` | `redact_json` |
| Sandbox scanning | `dibaso_workflows._sandbox_check` | `sandbox_scan_source` |
| Workflow projection | `dibaso_workflows.replayer.project_events` | `project_workflow_events` |
| Structured log JSON | `dibaso_common.observability.logging` | `format_json_log_record` |
| Master-data contact | `dibaso_rust.normalize_contact` directly | `normalize_contact` |

## Mandatory pattern — Python facade with fallback

Never call `dibaso_rust` directly from business code. Always wrap it:

```python
try:
    import dibaso_rust  # type: ignore[import-not-found]
    _RUST = True
except ImportError:  # pragma: no cover
    _RUST = False

def my_op(arg: str) -> str:
    if _RUST:
        return dibaso_rust.my_op(arg)
    return _python_fallback(arg)
```

Why:

* Tests, CI, and developer setups occasionally build without the Rust
  wheel (the bootstrap before `maturin develop`).
* The fallback path is the **parity oracle** for unit tests — it locks
  the canonical semantics.

## Mandatory pattern — parity test

For each new binding add a test in
[tests/unit/test_rust_bindings_parity.py](../../../tests/unit/test_rust_bindings_parity.py)
that calls **both** paths on the same input and asserts equality.

## Determinism

* Bindings touching the deterministic zone (`replayer`, `runtime`,
  `compiler`, `contracts/engine`) must use only pure-function Rust
  helpers — no clock, no RNG, no I/O.
* Add a `# pragma` comment in the Python wrapper noting the
  determinism guarantee.
* Behaviour changes require bumping `CURRENT_INTERPRETER_VERSION` and
  adding an `INTERPRETER_PATCHES` entry on the Python side; the Rust
  binary stays version-agnostic.

## Errors

* `serde_json` and similar parsing errors must be mapped to a typed
  `AppError` on the Python side. Never let a PyO3 exception propagate
  raw.
* The Rust function itself may return `Result<T, serde_json::Error>`
  and rely on the binding to convert.

## Build

```bash
.venv/bin/pip install maturin
.venv/bin/maturin develop --manifest-path libs/dibaso_rust_bindings/Cargo.toml
```

The wheel registers as `dibaso-rust-bindings 0.1.0` and exposes the
Python module name `dibaso_rust`.

## Roadmap

The strategic plan is
[`_devel/archive/150_rust_optimisation_plan.yaml`](../../../_devel/archive/150_rust_optimisation_plan.yaml);
the R09 deep-dive is
[`_devel/archive/151_R09_workflow_event_projection_plan.yaml`](../../../_devel/archive/151_R09_workflow_event_projection_plan.yaml).
A new candidate must clear the 2× speed-up bar to be accepted; below
that the Python implementation stays.
