# Customer Master Data Stewardship — Workflow Contract

> **Audience:** Contributors, integrators, AI agents | **Last reviewed:** 2026-03-24

## Overview

The customer master-data stewardship workflow is the canonical end-to-end demonstration of the dibaso-core framework. It covers contact creation, deduplication, enrichment, and approval with HITL for ambiguous cases.

## Workflow states

```
                       ┌──────────────┐
                       │  User/Agent  │
                       │   submits    │
                       │   contact    │
                       └──────┬───────┘
                              │
                              ▼
                    ┌─────────────────────┐
                    │  Normalize address   │
                    │  + compute name_key  │
                    └─────────┬───────────┘
                              │
                   ┌──────────┴──────────┐
                   │                     │
                   ▼                     ▼
          ┌───────────────┐    ┌─────────────────┐
          │ No match found │    │ Match(es) found │
          └───────┬───────┘    └────────┬────────┘
                  │                     │
                  ▼              ┌──────┴──────┐
         CREATED_NEW_PARTY       │             │
         _NEW_LOCATION           ▼             ▼
                          Same address,   Same name,
                          diff name       diff address
                              │                │
                              ▼                ▼
                    CREATED_NEW_PARTY   POSSIBLE_DUPLICATE
                    _LINKED_EXISTING    _REVIEW_REQUIRED
                    _LOCATION                  │
                                               ▼
                                       ┌──────────────┐
                                       │  HITL review  │
                                       │  (create_new  │
                                       │  / merge /    │
                                       │  cancel)      │
                                       └──────┬───────┘
                                              │
                                    ┌─────────┼──────────┐
                                    ▼         ▼          ▼
                              create_new    merge     cancel
```

## API routes

### core_api (deterministic)

| Method | Path | Purpose |
|--------|------|---------|
| POST | `/v1/examples/master-data/contacts` | Create/lookup contact |
| GET | `/v1/examples/master-data/contacts` | List contacts |
| GET | `/v1/examples/master-data/contacts/{party_id}` | Get contact |

### agent_api (AI-assisted)

| Method | Path | Purpose |
|--------|------|---------|
| POST | `/v1/examples/master-data/chat` | Natural language contact operations |
| POST | `/v1/examples/master-data/chat/resolve` | Resolve HITL decision |

### mcp_server (MCP tools)

| Tool | Purpose |
|------|---------|
| `customer_search` | Search for existing contacts |
| `customer_preview_create` | Preview a contact creation (normalization + match check) |
| `customer_commit_create` | Execute contact creation |
| `customer_resolve_duplicate` | Resolve a duplicate detection HITL case |

## Evidence behavior

Every request through this workflow produces an evidence trail:

1. **Request correlation** — `x-request-id` and `traceparent` headers propagated end-to-end
2. **Normalization evidence** — `address_hash`, `name_key`, `normalizer_backend`
3. **HITL evidence** (when applicable) — `response_id`, `decision`, `decided_by`, `decided_at`
4. **Structured logs** — JSON entries with `request_id`, `service`, `tenant_id`
5. **OpenTelemetry spans** — distributed traces linking UI → API → DB

## Seed data

The seed dataset at `seed/seed_data.json` contains 4 contacts that produce all 4 outcome paths:

- **contact_a**: Clean create (baseline)
- **contact_b**: Address collision (same normalized address, different name)
- **contact_c**: Fuzzy duplicate (phonetically similar name, different address → HITL)
- **contact_d**: Exact match (same normalized name + address → no write)

## Extension integration

The workflow exercises these extensions from `customer_master_data_pack`:

- `customer_notes_extension` — stores free-text notes on customer records
- `customer_linkedin_extension` — stores LinkedIn profile references
- `customer_vendor_bank_accounts_extension` — stores vendor bank account details

These extensions are activated through the Core Composition Framework (see `docs/architecture/extension_activation_runtime.md`).
