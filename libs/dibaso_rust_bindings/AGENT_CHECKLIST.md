# dibaso_rust_bindings — AGENT CHECKLIST

**Audience:** AI agents first, humans second  
**Last reviewed:** 2026-03-19

## Purpose

Guard rails and mandatory checks for changes to dibaso_rust_bindings — the Python-facing binding layer (PyO3) for Rust code used by the framework.

## Read before changing anything
- `libs/dibaso_rust_bindings/README.md`
- `crates/dibaso_rust_core/README.md`
- `docker/python/BUILD_MATRIX.md`

## Required outputs for non-trivial changes
- document any new binding surface
- add Python-side and Rust-side tests where appropriate
- keep free-threading/GIL assumptions explicit

## Validation steps
- Run the relevant unit/integration tests for the component you changed.

## Never do this
- duplicate business logic in both Python and Rust without a clear reason
- expand the binding surface casually without docs/tests

## Related docs

- `libs/dibaso_rust_bindings/README.md`
- `crates/dibaso_rust_core/README.md`
- `docker/python/BUILD_MATRIX.md`
