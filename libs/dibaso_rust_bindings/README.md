# dibaso_rust_bindings

**Audience:** humans and AI agents  
**Last reviewed:** 2026-03-19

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

## Related docs
- `crates/dibaso_rust_core/README.md`
- `libs/dibaso_rust_bindings/AGENT_CHECKLIST.md`
- `docker/python/BUILD_MATRIX.md`
