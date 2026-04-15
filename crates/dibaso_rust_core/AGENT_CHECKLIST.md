# dibaso_rust_core — AGENT CHECKLIST

**Audience:** AI agents first, humans second  
**Last reviewed:** 2026-03-19

## Purpose

Guard rails and mandatory checks for changes to dibaso_rust_core — pure Rust implementations for performance-sensitive and low-level framework functionality.

## Read before changing anything
- `crates/dibaso_rust_core/README.md`
- `docker/python/BUILD_MATRIX.md`

## Required outputs for non-trivial changes
- add Rust tests for new functionality
- document any new public functions consumed by bindings
- keep performance-oriented code deterministic and well-bounded

## Validation steps
- Run the relevant unit/integration tests for the component you changed.

## Never do this
- smuggle framework business truth into low-level Rust helpers
- change ABI expectations without updating bindings/docs

## Related docs

- `crates/dibaso_rust_core/README.md`
- `docker/python/BUILD_MATRIX.md`
