# Customer bundle extension example

**Audience:** humans and AI agents
**Last reviewed:** 2026-05-28

## Purpose

This directory contains a bundle-style example showing how multiple customer-facing extensions can be composed together into a single deployable unit.

Use this example to understand:
- extension bundle shape and manifest structure
- deterministic ordering and conflict handling across bundled extensions
- delivery/activation planning for grouped changes

## What's included

A bundle brings together multiple extension artifacts under one activation plan. This example demonstrates:
1. **Metadata patches** — how entity-level metadata from multiple extensions is merged
2. **SQL/migration coordination** — how Alembic revisions from extensions are ordered
3. **Conflict detection** — how the composition planner identifies and resolves collisions
4. **Delivery plan** — how the bundle is packaged for activation

## Relationship to customer_master_data_pack

`examples/customer_master_data_pack/` is the more comprehensive, flagship bundle example used for Phase 1 sign-off. This bundle example is a simpler illustration of the bundle concept. If you want the full production-grade reference, use `customer_master_data_pack`.

## Related docs

- [examples/customer_master_data_pack/README.md](../customer_master_data_pack/README.md)
- [docs/architecture/core_composition_framework.md](../../docs/architecture/core_composition_framework.md)
- [libs/dibaso_composition/README.md](../../libs/dibaso_composition/README.md)
