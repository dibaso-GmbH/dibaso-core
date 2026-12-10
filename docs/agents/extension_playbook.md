# Extension Playbook for AI Agents

This document tells future AI agents **exactly** how to extend dibaso-framework safely.

## Golden rules

- Prefer **extensions** over modifying base objects.
- Treat the backend API as the source of truth; the UI shell is a renderer.
- Every change must be **additive** unless a human explicitly approves a destructive migration.
- Every change must include:
  1. metadata patch
  2. migration artifact
  3. UI schema diff
  4. MCP/tool diff if applicable
  5. tests
  6. promotion plan

## Standard extension workflow

### Step 1 — Understand the target
Determine:
- logical entity (`customer`, `vendor`, `invoice`, ...)
- physical target (`mdm.customer_profile_ext`, `mdm.person_ext`, ...)
- visibility (`TENANT_PUBLIC`, `GROUP_SHARED`, `OWNER_CONFIDENTIAL`, internal-only, portal-visible)
- whether the field belongs on:
  - base entity
  - role-specific extension
  - relation table
  - document metadata
  - report output only

### Step 2 — Generate metadata
Produce patch artifacts under:
- `examples/<extension_name>/metadata/`

Must include:
- entity field definition
- UI patch
- security/visibility patch
- validation patch (if applicable)
- generated test plan

### Step 3 — Generate migration
If the change is stable/additive, create:
- Alembic revision under `apps/<owning_service>/alembic/versions/`
- optional raw SQL artifact under `examples/<extension_name>/sql/`
- for every column the migration creates, an entry in the manifest under `catalog_metadata.columns` with its `classification`; activation is denied without it (`EXT_COLUMN_CLASSIFICATION_REQUIRED`)

### Step 4 — Update UI contracts
If the field must appear in list/card metadata:
- update backend metadata endpoint generators
- update list/card projections
- update omnibar behavior if relevant

### Step 5 — Update tool contracts
If MCP or agent tools expose the entity:
- add tool diffs under `examples/<extension_name>/mcp/`
- ensure internal-only fields do not leak to partner tools

### Step 6 — Generate tests
Minimum tests:
- schema test
- API roundtrip test
- metadata/UI appearance test
- security/portal visibility test
- migration additive-only test

### Step 7 — Build promotion plan
Produce a `prod_promotion.plan.json` artifact that states:
- risk level
- additive/destructive classification
- standard suite to run
- extension-specific suite to run
- auto-promote allowed? yes/no

## Mandatory review questions

Before proposing promotion, answer:
1. Does this change alter tenant isolation?
2. Does it leak to customer/vendor portals?
3. Does it change default list/card projections?
4. Does it require backfill?
5. Is there any conflict with existing extensions?
6. Can the change be safely applied online?

## If uncertain
- prefer a preview-only plan
- ask for clarification
- do not generate destructive migrations automatically


## Special case: aggregate financial master-data extensions

Extensions like `party-bank-accounts` introduce a new aggregate rather than a single field. For these, agents must additionally generate:
- new logical entity definitions
- new UI tabs or nested components
- explicit security posture artifacts
- external validation adapter hooks
- a promotion plan that defaults to HITL even when the SQL is additive


## Bundle composition
Future agents must use `docs/agents/checklists/compose_bundle.yaml` when building a bundle from multiple extensions. Bundles are first-class governed artifacts and must include conflict analysis, deterministic ordering, an activation plan, and an effective snapshot hash.
