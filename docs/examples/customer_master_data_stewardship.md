# Customer Master Data Stewardship

> **Audience:** Contributors, integrators, AI agents | **Last reviewed:** 2026-03-20

**Status:** selected as the primary public flagship workflow for Phase 1 sign-off  
**Last updated:** 2026-03-19

This workflow is the public, end-to-end reference used to sign off **Phase 1 — Headless deterministic core + MCP MVP**.

## Purpose

Define the canonical contract for the customer master-data stewardship workflow — the primary public flagship used to validate that chat-first orchestration, deterministic APIs, MCP tooling, HITL ambiguity handling, observability, and the metadata-driven UI all work end-to-end in a single coherent story.

## Why this workflow
It is the best fit for the public framework because it exercises:
- deterministic customer master-data APIs
- the metadata-driven UI shell
- MCP and agent-facing entry points
- optional AI-assisted ambiguity handling
- evidence, request correlation, and HITL behavior
- extension examples already present in the public repo

---

## Workflow contract

### Trigger
A human user, AI agent, or MCP client wants to **create or look up a customer contact** in the public example domain.

### Actors
| Actor | Entry point |
|-------|------------|
| Human (browser) | `ui_shell` omnibar → `/v1/examples/master-data/contacts` |
| Human (API) | `curl POST /v1/examples/master-data/contacts` on `core_api` |
| AI agent (chat) | `POST /v1/examples/master-data/chat` on `agent_api` |
| MCP client | `customer_search`, `customer_preview_create`, `customer_commit_create`, `customer_resolve_duplicate` tools on `mcp_server` |

### Sequence — happy path (clean create)

```
User/Agent                      core_api / agent_api              PostgreSQL (mdm)
  │                                    │                               │
  ├─ POST /contacts ──────────────────►│                               │
  │  {first_name, last_name,           │── normalize address ────────►│
  │   street, postal, city, CC}        │                               │
  │                                    │◄─ no existing match ─────────│
  │                                    │── INSERT party, person, ────►│
  │                                    │   location, party_location   │
  │◄── 200 CREATED_NEW_PARTY ─────────│                               │
  │    {party_id, location_id,         │                               │
  │     normalized_address,            │                               │
  │     address_hash, name_key}        │                               │
```

### Sequence — duplicate review (HITL path)

```
User/Agent                      agent_api                    PostgreSQL (workflow)
  │                                │                              │
  ├─ POST /chat ──────────────────►│                              │
  │  "Create contact Meyer,        │── create_or_merge_contact ──►│
  │   Rhonestr 14, 1204 Genf, CH"  │                              │
  │                                │◄─ POSSIBLE_DUPLICATE ────────│
  │                                │── INSERT hitl_request ───────►│
  │◄── awaiting_user_confirmation ─│   (status=PENDING)           │
  │    {response_id, options:      │                              │
  │     [create_new, cancel]}      │                              │
  │                                │                              │
  ├─ POST /chat/resolve ──────────►│                              │
  │  {response_id,                 │── force_create_contact ──────►│
  │   decision: create_new}        │── UPDATE hitl_request ───────►│
  │                                │   (status=APPROVED)          │
  │◄── completed ──────────────────│                              │
  │    {party_id, evidence}        │                              │
```

### Sequence — address collision (linked existing location)

```
User                            core_api                     PostgreSQL (mdm)
  │                                │                              │
  ├─ POST /contacts ──────────────►│                              │
  │                                │── normalize address ────────►│
  │                                │◄─ location EXISTS,           │
  │                                │   person does NOT ───────────│
  │                                │── INSERT party+person ───────►│
  │                                │── link to existing location──►│
  │◄── CREATED_NEW_PARTY_ ────────│                              │
  │    LINKED_EXISTING_LOCATION    │                              │
```

### Sequence — existing match found

```
User                            core_api                     PostgreSQL (mdm)
  │                                │                              │
  ├─ POST /contacts ──────────────►│                              │
  │                                │── normalize ────────────────►│
  │                                │◄─ same name_key + same       │
  │                                │   location ──────────────────│
  │◄── EXISTING_MATCH_FOUND ───────│                              │
  │    {existing_party_id}         │                              │
```

### Ambiguity cases
"Same address" means the same location: the same official reference address (`address_ref`, e.g.
`CH:101456133`, resolved by `libs/dibaso_address` from the country's address register, so
"Rhonestrasse 14, 1204 Genf" equals "Rue du Rhône 14, 1204 Genève"), otherwise the same
`address_hash`. Locations created before reference data was loaded get their `address_ref` from the
backfill after the next load; two such locations with one ref become an `address-ref-review`
steward review that merges them once approved. A street spelling the register does not know
("Via del Rodano 14, 1204 Ginevra") can get an opt-in AI proposal (`street-alias-review`): the AI
only proposes one of the postcode's official streets, the steward approves it, and the tenant's
`mdm.street_alias` lets the next backfill resolve the location.

1. **Same name, different address** → `POSSIBLE_DUPLICATE_REVIEW_REQUIRED` → HITL
2. **Same address, different name** → `CREATED_NEW_PARTY_LINKED_EXISTING_LOCATION` (auto-resolve)
3. **Same name + same address** → `EXISTING_MATCH_FOUND` (no write)
4. **No match** → `CREATED_NEW_PARTY_NEW_LOCATION` (auto-create)

### Evidence and observability
Every request produces:
- `request_id` (UUID, set by `RequestContextMiddleware`)
- `trace_id` / `traceparent` (OpenTelemetry)
- normalization evidence: `address_hash`, `name_key`, `normalizer_backend`
- HITL evidence: `response_id`, `decision`, `decided_by`, `decided_at`
- structured JSON log entries with `request_id`, `service`, `tenant_id`

### Expected outputs per path
| Path | HTTP status | `outcome` field |
|------|-----------|----------------|
| Clean create (new address) | 200 | `CREATED_NEW_PARTY_NEW_LOCATION` |
| Clean create (existing address) | 200 | `CREATED_NEW_PARTY_LINKED_EXISTING_LOCATION` |
| Duplicate review needed | 200 | `POSSIBLE_DUPLICATE_REVIEW_REQUIRED` |
| Existing match | 200 | `EXISTING_MATCH_FOUND` |
| HITL resolved (create) | 200 | `CREATED_NEW_PARTY_NEW_LOCATION` (via force) |
| HITL resolved (cancel) | 200 | completed, no party created |

---

## Success criteria

### Clean create
- New party + person + location rows exist in `mdm.*`
- Response includes `party_id`, `location_id`, `normalized_address`
- Request correlation ID is present in response headers and logs

### Duplicate review
- `workflow.hitl_request` row created with `status=PENDING`
- Chat response returns `awaiting_user_confirmation` with `response_id`
- Resolve endpoint transitions to `APPROVED` or `REJECTED`
- `decided_by` and `decided_at` are populated

### Address collision
- No new location created; existing `location_id` reused
- New `party_location` link created

### Enrichment warning
- Extension fields (notes, linkedin_profile_url, bank accounts) are optional
- Missing extension data produces non-fatal warnings, not errors

---

## Minimum story the framework must support
1. A user or MCP client searches for or opens a customer record.
2. The UI shell renders list/card views from backend metadata.
3. The customer can be enriched or updated through deterministic APIs.
4. If ambiguity exists (for example duplicate or fuzzy-match review), the agent path can request human confirmation.
5. The action result is observable through logs, traces, metrics, and evidence references.
6. The same business path can be demonstrated from:
   - the browser UI
   - direct API calls
   - MCP tool usage

## Recommended demo sequence
1. Open the customer list in `ui_shell`.
2. Use the omnibar to search for a customer by name/city.
3. Open the card view and inspect dynamic extension fields such as `notes` and `linkedin_profile_url`.
4. Trigger an AI-assisted customer update or enrichment path.
5. Demonstrate ambiguity review / HITL where relevant.
6. Show the correlated request ID, trace, and evidence output.
7. Repeat the same or related action through MCP.

## Milestone status
This workflow was the **primary reference** for Phase 1 sign-off (now **complete**). See `ROADMAP.md` for current status.
Before claiming Phase 1 complete, ensure:
- UI path works end-to-end
- API path works end-to-end
- MCP path works end-to-end
- observability and AI runtime gaps that affect this workflow are closed

## Runnable example

The `examples/customer_master_data_stewardship/` directory contains:
- Deterministic seed data (`seed/seed_data.json`) with 4 contacts covering all ambiguity paths
- Evidence bundle example (`docs/evidence_bundle_example.json`) showing all retrieved inputs and decisions
- API integration tests (`tests/test_workflow_api.py`)
- UI test steps (`tests/test_workflow_ui.md`)

See `examples/customer_master_data_stewardship/README.md` for details.
- the workflow has integration/E2E coverage and at least one bounded resilience/load scenario

## MCP tool schemas (Phase 1)

| Tool | Input | Output | Description |
|------|-------|--------|-------------|
| `customer_search` | `query: str` | list of matching contacts | Search contacts by name/city |
| `customer_preview_create` | `first_name, last_name, street_line, postal_code, city, country_code` | preview result with outcome + normalization | Dry-run create to detect duplicates |
| `customer_commit_create` | same as preview | committed result with party_id | Force-create after preview |
| `customer_resolve_duplicate` | `response_id, decision` | resolved result | Resolve a pending HITL review |

## Components involved
- `apps/core_api`
- `apps/agent_api`
- `apps/mcp_server`
- `apps/ui_shell`
- `libs/dibaso_examples`
- `libs/dibaso_testkit`
- `libs/dibaso_common/src/dibaso_common/observability`
- `libs/dibaso_ai_runtime`

## Related docs
- `ROADMAP.md`
- `docs/architecture/observability_ai_runtime.md`
- `docs/architecture/ui_shell_spec.md`
- `docs/architecture/ui_flow_spec.md`
- `examples/customer_master_data_pack/README.md`
- `docs/agents/examples/customer_master_data_stewardship_prompt.md`

## Integration test coverage
- `tests/integration/test_customer_master_data_stewardship_api.py` — REST paths (clean create, duplicate detection, existing match, address collision, HITL chat flow)
- `tests/integration/test_customer_master_data_stewardship_mcp.py` — MCP tool paths (customer_search, customer_preview_create, customer_commit_create, customer_resolve_duplicate)

## Evidence and seed artifacts
- `examples/customer_master_data_pack/evidence/example_evidence_bundle.json` — reference evidence bundle
- `examples/customer_master_data_pack/evidence/example_transcript.json` — reference chat transcript
- `examples/customer_master_data_pack/seed/customer_master_data_seed.json` — deterministic contacts exercising all four ambiguity outcomes
