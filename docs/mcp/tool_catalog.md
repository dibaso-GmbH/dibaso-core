# MCP Tool Catalog

**Audience:** developers, integrators, AI agents  
**Last reviewed:** 2026-11-23

## Purpose

Complete catalog of all MCP tools registered in `apps/mcp_server`.  Each tool includes its input parameters, output schema, and behavioral notes.

---

## Customer Master Data Stewardship Tools

These tools implement the public flagship workflow for customer contact management.

### `customer_search`

Search contacts by name or city within the current tenant.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `query` | `string` | yes | Fuzzy name or city search term |
| `access_token` | `string` | no | Bearer token (extracted from MCP context if absent) |

**Output:**
```json
{
  "tenant_id": "uuid",
  "matches": [
    {
      "party_id": "uuid",
      "first_name": "string",
      "last_name": "string",
      "city": "string | null",
      "score": "float | null"
    }
  ],
  "request_id": "string",
  "trace_id": "string"
}
```

**Notes:**
- Uses PostgreSQL `pg_trgm` similarity for fuzzy name matching.
- Returns up to 20 matches ordered by similarity score.
- City matching is case-insensitive substring (`ILIKE`).

---

### `customer_preview_create`

Dry-run contact creation to detect duplicates and preview address normalization.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `first_name` | `string` | yes | First name |
| `last_name` | `string` | yes | Last name |
| `street_line` | `string` | yes | Street address |
| `postal_code` | `string` | yes | Postal / ZIP code |
| `city` | `string` | yes | City name |
| `country_code` | `string` | yes | ISO 3166-1 alpha-2 country code |
| `access_token` | `string` | no | Bearer token |

**Output:**
```json
{
  "outcome": "created | existing_match | duplicate_requires_review",
  "party_id": "uuid | null",
  "normalized_address": {
    "country_code": "string",
    "postal_code": "string",
    "city": "string",
    "street_line": "string"
  },
  "duplicates": [{"party_id": "uuid"}],
  "request_id": "string",
  "trace_id": "string"
}
```

**Notes:**
- Does **not** create any database records.
- Address normalization uses the Rust normalizer when available, with Python fallback.
- The `outcome` field indicates what would happen if `customer_commit_create` is called.

---

### `customer_commit_create`

Create or merge a customer contact. Same logic as the REST and chat paths.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `first_name` | `string` | yes | First name |
| `last_name` | `string` | yes | Last name |
| `street_line` | `string` | yes | Street address |
| `postal_code` | `string` | yes | Postal / ZIP code |
| `city` | `string` | yes | City name |
| `country_code` | `string` | yes | ISO 3166-1 alpha-2 country code |
| `access_token` | `string` | no | Bearer token |

**Output:**
```json
{
  "status": "created | merged | awaiting_user_confirmation | existing_match",
  "party_id": "uuid | null",
  "response_id": "uuid | null",
  "message": "string",
  "request_id": "string",
  "trace_id": "string"
}
```

**Notes:**
- When `status` is `awaiting_user_confirmation`, a `workflow.hitl_request` row is created with `status=PENDING`.
- The `response_id` is needed to resolve the review via `customer_resolve_duplicate`.
- Status mapping from internal outcomes:
  - `CREATED_NEW_PARTY_NEW_LOCATION` → `created`
  - `CREATED_NEW_PARTY_LINKED_EXISTING_LOCATION` → `merged`
  - `POSSIBLE_DUPLICATE_REVIEW_REQUIRED` → `awaiting_user_confirmation`
  - `EXISTING_MATCH_FOUND` → `existing_match`

---

### `customer_resolve_duplicate`

Resolve a pending HITL duplicate review.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `response_id` | `string` | yes | UUID from `customer_commit_create` response |
| `decision` | `string` | yes | `create_new_at_new_location` or `cancel` |
| `access_token` | `string` | no | Bearer token |

**Output:**
```json
{
  "status": "created | cancelled",
  "party_id": "uuid | null",
  "message": "string",
  "request_id": "string",
  "trace_id": "string"
}
```

**Notes:**
- Only valid when the referenced `hitl_request` has `status=PENDING`.
- `create_new_at_new_location` forces creation of a new party; `cancel` rejects the request.

---

## Workflow Orchestration Tools

These tools expose the native workflow engine (`libs/dibaso_workflows`) to MCP
clients. All queries run under `rls_connection` with the caller's security
context. Run/task/event identifiers are UUID strings. "Not found" conditions
are returned as `{"error": "<message>"}` rather than raised. If the server's
database pool is not initialised, every tool raises `DB_NOT_READY`.

### `start_workflow`

Start a run of the latest enabled workflow definition for a slug.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `slug` | `string` | yes | Workflow definition slug |
| `input_json` | `object` | no | Run input payload |
| `trigger_kind` | `string` | no | Trigger kind (default `API`) |
| `primary_resource_urn` | `string` | no | URN of the primary business resource |
| `idempotency_key` | `string` | no | Client idempotency key |
| `access_token` | `string` | no | Bearer token |

**Output:**
```json
{"run_id": "uuid", "slug": "string", "status": "QUEUED"}
```

**Notes:**
- Selects the highest `version_ordinal` among enabled definitions for `slug`.
  If none is found it returns `{"error": "No enabled workflow definition for slug=..."}`.
- Creates the run and the start-node task in `QUEUED` state. The `job_worker`
  scheduler then picks it up.

---

### `get_workflow_status`

Get a run with its tasks and recent events.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `run_id` | `string` | yes | Workflow run UUID |
| `access_token` | `string` | no | Bearer token |

**Output:**
```json
{
  "run": {
    "run_id": "uuid", "slug": "string", "version": "string", "status": "string",
    "started_at": "datetime", "ended_at": "datetime | null", "trigger_kind": "string",
    "collab_thread_id": "uuid | null", "run_revision": "int"
  },
  "tasks": [
    {"task_id": "uuid", "node_key": "string", "status": "string", "actor_kind": "string",
     "attempt": "int", "started_at": "datetime | null", "ended_at": "datetime | null"}
  ],
  "recent_events": [
    {"event_type": "string", "from_status": "string | null", "to_status": "string | null",
     "actor": "string", "created_at": "datetime"}
  ]
}
```

**Notes:**
- Tasks are ordered by creation time. `recent_events` holds the 20 newest
  `biz_run_event` rows, newest first.

---

### `list_pending_approvals`

List workflow tasks waiting for approval.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `access_token` | `string` | no | Bearer token |

**Output:**
```json
{
  "pending_approvals": [
    {"task_id": "uuid", "run_id": "uuid", "node_key": "string",
     "assignee_ref": "string | null", "slug": "string", "version": "string"}
  ]
}
```

**Notes:**
- Returns up to 50 tasks in `WAITING_APPROVAL`, oldest first.

---

### `approve_task`

Approve a workflow task that is waiting for approval.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `task_id` | `string` | yes | Task UUID |
| `reason` | `string` | no | Approval rationale (recorded on the event) |
| `evidence_ref` | `string` | no | Reference to supporting evidence |
| `access_token` | `string` | no | Bearer token |

**Output:**
```json
{"task_id": "uuid", "status": "APPROVED"}
```

**Notes:**
- Only transitions tasks currently in `WAITING_APPROVAL`. Otherwise it returns
  `{"error": "Task ... not found or not in WAITING_APPROVAL state"}`.
- Appends a `TASK_APPROVED` event with `reason` / `evidence_ref`. The actor is
  the caller's principal.

---

### `rewind_run`

Rewind a workflow run so it resumes from a specific node.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `run_id` | `string` | yes | Workflow run UUID |
| `from_node_key` | `string` | yes | Node to re-execute from |
| `mode` | `string` | no | Rewind mode, recorded on the event (default `reset_downstream`) |
| `reason` | `string` | no | Rewind rationale |
| `access_token` | `string` | no | Bearer token |

**Output:**
```json
{"run_id": "uuid", "run_revision": "int", "from_node_key": "string"}
```

**Notes:**
- Increments `run_revision` and sets the run to `RUNNING`.
- Cancels non-terminal tasks for `from_node_key` and queues a fresh task for that node.
- Appends a `RUN_REWOUND` event. History is never rewritten.

---

### `add_workflow_comment`

Add a comment to a workflow run's collaboration thread.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `run_id` | `string` | yes | Workflow run UUID |
| `body_markdown` | `string` | yes | Comment body (Markdown) |
| `access_token` | `string` | no | Bearer token |

**Output:**
```json
{"comment_id": "uuid", "thread_id": "uuid"}
```

**Notes:**
- Requires the run to have a `collab_thread_id`. Otherwise it returns `{"error": ...}`.
- Goes through `dibaso_collaboration.services.add_comment_with_event`, so the
  normal notification pipeline applies.

---

## Inventory & Invoicing Tools

Demonstration tools for core ERP functionality.

### `check_inventory_levels`

Check inventory levels for an item across warehouses.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `item_id` | `string` | yes | The item identifier |
| `access_token` | `string` | no | Bearer token |

**Output:**
```json
{
  "tenant_id": "uuid | null",
  "item_id": "string",
  "by_warehouse": [
    {"warehouse_id": "string", "qty": "string"}
  ]
}
```

---

### `generate_unpaid_invoice_report`

Generate a report of unpaid invoices.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `access_token` | `string` | no | Bearer token |

**Output:**
```json
{
  "tenant_id": "uuid | null",
  "rows": [
    {
      "invoice_id": "string",
      "customer_id": "string",
      "due_date": "string (ISO 8601)",
      "amount": "string",
      "currency": "string",
      "status": "string"
    }
  ]
}
```

**Notes:**
- Returns up to 100 invoices ordered by due date ascending.

---

## Related docs

- [docs/mcp/README.md](README.md)
- [docs/mcp/resource_catalog.md](resource_catalog.md)
- [docs/mcp/prompt_catalog.md](prompt_catalog.md)
- [apps/mcp_server/README.md](../../apps/mcp_server/README.md)
- [docs/examples/customer_master_data_stewardship.md](../examples/customer_master_data_stewardship.md)
