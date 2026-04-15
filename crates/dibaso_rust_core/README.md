# dibaso_rust_core

**Audience:** humans and AI agents  
**Last reviewed:** 2026-03-19

## Purpose
`dibaso_rust_core` holds pure Rust implementations for performance-sensitive or low-level framework functionality.

## Responsibilities
- CPU-heavy utility logic
- deterministic helpers that benefit from Rust performance
- stable internal APIs for Python bindings

## Rules
- do not add Python packaging logic here
- document public Rust APIs if they are consumed from bindings
- keep tests near the Rust code where practical

## Related docs
- `crates/README.md`
- `libs/dibaso_rust_bindings/README.md`
