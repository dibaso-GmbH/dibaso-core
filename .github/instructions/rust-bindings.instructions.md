---
applyTo: "crates/**,libs/dibaso_rust_bindings/**,libs/dibaso_common/src/dibaso_common/phonetic*,libs/dibaso_common/src/dibaso_common/matching*,libs/dibaso_ui_runtime/src/dibaso_ui_runtime/etag*"
---
# Rust performance bindings

- Hot-path Rust lives in `crates/dibaso_rust_core/`, exposed via `libs/dibaso_rust_bindings` (PyO3, module `dibaso_rust`). Import only through the Python facades (`dibaso_common.phonetic`, `dibaso_common.matching`, `dibaso_ui_runtime.etag`, …), never `import dibaso_rust` in business code.
- A new binding must clear a measured **2× speed-up** over Python or is rejected ([_devel/archive/150_rust_optimisation_plan.yaml](../../_devel/archive/150_rust_optimisation_plan.yaml), closed 2026-05-28).
- Every binding ships a parity test in [tests/unit/test_rust_bindings_parity.py](../../tests/unit/test_rust_bindings_parity.py) and a Python fallback that locks the canonical semantics.
- Avoid Python→Rust massive rowset transfers (CONTRIBUTING.md PR checklist).
- Pattern, build, determinism: [docs/agents/skills/rust_bindings_pattern.md](../../docs/agents/skills/rust_bindings_pattern.md).
