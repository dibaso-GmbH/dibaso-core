# docs/examples

**Audience:** humans and AI agents
**Last reviewed:** 2026-05-28

## Purpose

This directory contains narrative documentation for major public example domains and extension scenarios. It explains **what the examples demonstrate** and **how they relate to the framework's composition and extension model**.

## What counts as an example

An "example" in this framework is a self-contained extension, bundle, or data pack that demonstrates how to use the composition framework to add domain-specific behavior. Examples live under `examples/` in the repository root; this directory holds their narrative documentation.

## Flagship examples

| Example | Description |
|---------|-------------|
| `examples/customer_master_data_pack/` | The primary public flagship — a bundle demonstrating master-data stewardship with metadata, SQL, UI, and deployment artifacts. |
| `examples/customer_notes_extension/` | A single-extension example showing how to add a notes capability to the customer domain. |
| `examples/customer_linkedin_extension/` | An extension adding LinkedIn profile integration to customer records. |
| `examples/customer_vendor_bank_accounts_extension/` | An extension adding vendor bank account management with security posture docs. |
| `examples/customer_bundle_extension/` | A bundle-style example composing multiple extensions together. |

## Phase 1 flagship workflow

- `docs/examples/customer_master_data_stewardship.md` — selected public flagship workflow for Phase 1 sign-off. This is the primary end-to-end scenario used to validate composition, MCP, UI rendering, and observability.

## Related docs

- [examples/](../../examples/) — source code for all example extensions and bundles
- [docs/agents/examples/README.md](../agents/examples/README.md) — agent-oriented example usage guidance
- [docs/architecture/core_composition_framework.md](../architecture/core_composition_framework.md) — composition model
- [ROADMAP.md](../../ROADMAP.md) — current phase status and roadmap
