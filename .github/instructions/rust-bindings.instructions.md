---
applyTo: "crates/**,libs/dibaso_rust_bindings/**,libs/dibaso_common/src/dibaso_common/phonetic*,libs/dibaso_common/src/dibaso_common/matching*,libs/dibaso_ui_runtime/src/dibaso_ui_runtime/etag*"
---
# Rust performance bindings

- Hot-path Rust lives in `crates/dibaso_rust_core/` and is exposed to Python via `libs/dibaso_rust_bindings` (PyO3, module name `dibaso_rust`). Always import through the Python facade modules (`dibaso_common.phonetic`, `dibaso_common.matching`, `dibaso_ui_runtime.etag`, etc.) — never `import dibaso_rust` from business code.
- New candidates must clear a measured **2× speed-up bar** vs the Python implementation, or they are rejected. The strategic plan is [_devel/archive/150_rust_optimisation_plan.yaml](../../_devel/archive/150_rust_optimisation_plan.yaml) (closed 2026-05-28).
- Every binding ships with a parity test in [tests/unit/test_rust_bindings_parity.py](../../tests/unit/test_rust_bindings_parity.py) and a Python fallback that locks the canonical semantics.
- Avoid Python→Rust massive rowset transfers (CONTRIBUTING.md PR checklist).
- Full pattern, build instructions, and determinism rules: [docs/agents/skills/rust_bindings_pattern.md](../../docs/agents/skills/rust_bindings_pattern.md).
