# dibaso_examples

**Audience:** humans and AI agents
**Last reviewed:** 2026-12-09

## Purpose

`dibaso_examples` contains public, runnable example logic used to demonstrate how the framework is meant to be extended and consumed. This library is the **runtime home** for example domains — it provides the actual routers, metadata, and endpoints that power the example scenarios.

## Responsibilities

- Hold example routers, metadata, and public demo domain behavior
- Expose realistic examples for UI metadata, extension previews, and composition
- Remain clearly separated from proprietary ERP logic

## Typical contents

| Area | Description |
|------|-------------|
| Customer master-data examples | Example CRUD/list endpoints for customer entities |
| Extension preview helpers | Endpoints showing how extension metadata is surfaced |
| UI metadata/data example endpoints | Metadata-driven list/card rendering examples |
| Session/bootstrap example endpoints | Auth/session demonstration routes |
| Address-ref backfill (`master_data.py`) | `backfill_address_refs` gives locations their official `address_ref` after a reference load, or opens an `address-ref-review` steward review (merge into the location holding the ref, replace or clear a retired ref); the platform-only system step `apply_address_ref_review` applies an approved review (plan 192 P5) |
| Street-alias proposals (`master_data.py`) | Opt-in (`DIBASO_ADDRESS_ALIAS_PROPOSALS_PER_CYCLE`): after the backfill, up to that many `street-alias-review` runs per tenant for locations still unresolved after the latest load (one per postcode, alias key and load; postcodes with more than 200 official street names are skipped). `check_street_alias_proposal` keeps only a listed candidate, `apply_street_alias` stores the approved `mdm.street_alias` and queues the tenant's unresolved locations of that country for the next backfill (plan 192 P6) |

## Public flagship workflow

This component participates in the **Customer Master Data Stewardship** workflow that is being used as the primary public Phase 1 sign-off reference. See:
- [docs/examples/customer_master_data_stewardship.md](../../docs/examples/customer_master_data_stewardship.md)
- [ROADMAP.md](../../ROADMAP.md)

## Related docs

- [examples/](../../examples/) — extension package source code
- [libs/dibaso_examples/AGENT_CHECKLIST.md](AGENT_CHECKLIST.md)
- [docs/agents/extension_playbook.md](../../docs/agents/extension_playbook.md)
