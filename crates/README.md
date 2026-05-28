# Rust workspace

**Audience:** humans and AI agents
**Last reviewed:** 2026-05-28

## Purpose

This directory contains the Rust workspace used for framework hot paths and Python bindings.

## Structure

- `dibaso_rust_core/` — pure Rust core logic (hashing, validation, performance-critical operations)
- Python bindings live separately under `libs/dibaso_rust_bindings/`

## Current phase relevance

The Rust workspace is **active and current**. It provides production-ready hot-path implementations that are consumed by the Python backend via bindings. This is not experimental — the Rust core is integrated into the build and test pipeline.

## Design rule

Keep pure Rust logic independent of Python packaging concerns where possible. Bindings should remain thin.

## Building

```bash
# Build the Rust workspace
cargo build --manifest-path crates/Cargo.toml

# Run Rust tests
cargo test --manifest-path crates/Cargo.toml
```

## Related docs

- [crates/dibaso_rust_core/README.md](dibaso_rust_core/README.md)
- [libs/dibaso_rust_bindings/README.md](../libs/dibaso_rust_bindings/README.md)
- [docker/python/README.md](../docker/python/README.md)
