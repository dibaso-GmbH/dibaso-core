# MCP Tool Catalog

**Audience:** developers, integrators, AI agents  
**Last reviewed:** 2026-12-09

## Purpose

Complete catalog of all MCP tools registered in `apps/mcp_server`.  Each tool includes its input parameters, output schema, and behavioral notes.

---

## AI data clearance

A model reads every tool result, so each result passes the clearance of
[plan 199](../../_devel/archive/199_ai_data_clearance.yaml) before it leaves the server.

- Each output property in `public_catalog.json` names the column it comes from
  (`x-column`) or, for a value no column holds, its class (`x-classification`).
  The label of that column decides. A property with neither is withheld.
- The caller is in zone `EXTERNAL` unless its OAuth client id (`azp` claim) is
  listed in `DIBASO_AI_LOCAL_MCP_CLIENTS`. An external caller reads the classes
  `PUBLIC` and `INTERNAL`; a local one reads every column that is labelled and
  not masked `HIDE`.
- A column the tenant has released is read by an external caller like by a
  local one, until the release's last day. A release is requested with
  `POST /v1/ai/clearance/releases` (core_api) and decided in the
  `ai-field-release` workflow by a tenant admin other than the requester;
  `HR_SENSITIVE` columns and columns masked `HIDE` cannot be released.
- `DIBASO_AI_CLEARANCE_MODE=enforce` removes the other values and adds
  `withheld`, the sorted list of columns left out. Unset or `observe`, the
  result is sent unchanged.
- Every result leaves one `AI_DATA_CLEARANCE` row in the tenant's audit log
  (`audit.event_log`, insert-only for the application): the tool, the zone,
  the mode, the client id, each column with its classification, its level and
  the number of values, and the columns withheld. It holds no value.
- `null` values and error results pass unchanged.

`customer_search` for an external caller in `enforce`:

```json
{
  "tenant_id": "uuid",
  "matches": [{"party_id": "uuid", "score": 0.57}],
  "request_id": "string",
  "trace_id": "string",
  "withheld": ["mdm.location.city", "mdm.person.first_name", "mdm.person.last_name"]
}
```

Placeholders for names and aggregates for amounts are later phases of the plan;
until then such values are withheld, not replaced.

---

## Customer Master Data Stewardship Tools

These tools implement the public flagship workflow for customer contact management.

Errors are returned as `{"error_code", "error", "request_id", "trace_id"}`
(see [Error results](#error-results)). Codes used here: `DB_NOT_READY`,
`MCP_QUERY_EMPTY`, `MCP_MISSING_TENANT`, `MCP_INVALID_DECISION`,
`VALIDATION_INVALID_REQUEST` (`response_id` is not a UUID), `MCP_HITL_NOT_FOUND`,
`MCP_HITL_ALREADY_RESOLVED`.

### `customer_search`

Search contacts by name or city within the current tenant.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `query` | `string` | yes | Fuzzy name or city search term |
| `access_token` | `string` | no | Bearer token; used only when the MCP HTTP request has no `Authorization: Bearer` header (all tools) |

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
  "outcome": "created | existing_address | existing_match | duplicate_requires_review",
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
- `existing_address`: the address is known but no contact with this name; a commit links the new contact to that location (`merged`).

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
- Only valid when the referenced `hitl_request` has `status=PENDING`; the status change claims the request, so concurrent calls resolve it once.
- `create_new_at_new_location` forces creation of a new party; `cancel` rejects the request.

---

## Workflow Orchestration Tools

These tools expose the native workflow engine (`libs/dibaso_workflows`) to MCP
clients. They call `dibaso_workflows.control` and the run launcher, the same
functions the core_api REST routes use, so MCP and REST enforce identical
invariants. All queries run under `rls_connection` with the caller's security
context. Run, task and event identifiers are UUID strings.

> ⚠️ **`approve_task` is disabled by default.** It returns
> `MCP_TASK_APPROVAL_DISABLED` unless the MCP server runs with
> `DIBASO_MCP_ALLOW_TASK_APPROVAL=1`. See [`approve_task`](#approve_task) and the
> decision record [docs/architecture/mcp_task_approval_gate.md](../architecture/mcp_task_approval_gate.md).

### Error results

Tools never raise. Failures come back as:

```json
{"error_code": "MCP_RUN_NOT_FOUND", "error": "Workflow run … not found.", "request_id": "string", "trace_id": "string"}
```

`error` is resolved from the error catalog in the caller's locale. Branch on
`error_code`, never on `error`. Codes shared by every workflow tool:

| Code | When |
|------|------|
| `DB_NOT_READY` | The server's database pool is not initialised |
| `VALIDATION_INVALID_REQUEST` | A `run_id` / `task_id` argument is not a UUID |

---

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
{
  "run_id": "uuid",
  "slug": "string",
  "version": "string",
  "status": "QUEUED | <existing run status>",
  "reused": false,
  "collab_thread_id": "uuid | null"
}
```

**Errors:** `MCP_DEFINITION_NOT_FOUND` (no enabled definition for `slug`).

**Notes:**
- Uses the shared launcher (`dibaso_workflows.launcher.start_workflow_run`):
  it picks the highest `version_ordinal` among enabled definitions, creates the
  run and the start-node task in the canonical input envelope, and emits
  `RUN_STARTED`. A collaboration thread is attached (best-effort).
- With an `idempotency_key` already used for this definition, the existing run
  is returned with `reused: true`. No second run, event or thread is created.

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

**Errors:** `MCP_RUN_NOT_FOUND`.

**Notes:**
- Tasks are ordered by creation time. `recent_events` holds the 20 newest
  `biz_run_event` rows, newest first.

---

### `list_pending_approvals`

List workflow tasks waiting for approval. Read-only and **always available**,
even when approving over MCP is disabled.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `access_token` | `string` | no | Bearer token |

**Output:**
```json
{
  "pending_approvals": [
    {"task_id": "uuid", "run_id": "uuid", "node_key": "string",
     "assignee_ref": "string | null", "slug": "string", "version": "string"}
  ],
  "approval_via_mcp_enabled": false
}
```

**Notes:**
- Returns up to 50 tasks in `WAITING_APPROVAL`, oldest first.
- `approval_via_mcp_enabled` reflects `DIBASO_MCP_ALLOW_TASK_APPROVAL`. When it
  is `false`, clients should tell the user to approve in the UI or REST API
  rather than call `approve_task`.

---

### `approve_task`

Approve a workflow task that is waiting for approval.

> 🔒 **Disabled by default, operator opt-in.** Unless the MCP server runs with
> `DIBASO_MCP_ALLOW_TASK_APPROVAL=1`, this tool returns
> `MCP_TASK_APPROVAL_DISABLED` and changes nothing.
>
> **Why:** every MCP call is made by an AI model. With a person's token (Claude
> Desktop, IDEs) the server sees that person, so an enabled `approve_task` lets
> the model approve *as them*, possibly after a prompt injection in the data it
> read. Full reasoning, threat scenarios, options considered and how to enable
> safely: [docs/architecture/mcp_task_approval_gate.md](../architecture/mcp_task_approval_gate.md).

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `task_id` | `string` | yes | Task UUID |
| `reason` | `string` | no | Approval rationale (recorded on the decision and event) |
| `evidence_ref` | `string` | no | Reference to supporting evidence |
| `access_token` | `string` | no | Bearer token |

**Output:**
```json
{"task_id": "uuid", "status": "APPROVED"}
```

**Gates, in order:**

| # | Check | Error |
|---|-------|-------|
| 1 | `DIBASO_MCP_ALLOW_TASK_APPROVAL` is enabled (checked before auth / DB) | `MCP_TASK_APPROVAL_DISABLED` |
| 2 | Caller's `principal_type` is `HUMAN` | `MCP_TASK_APPROVAL_PRINCIPAL_FORBIDDEN` |
| 3 | `task_id` is a UUID | `VALIDATION_INVALID_REQUEST` |
| 4 | Run with `require_assignee_role: true` → approver holds the role the task is assigned to | `WF_APPROVAL_ROLE_REQUIRED` |
| 4 | Run with `require_distinct_approver: true` → approver ≠ requester | `WF_APPROVAL_SELF_APPROVAL_FORBIDDEN` |
| 5 | Task exists and is `WAITING_APPROVAL` | `MCP_TASK_NOT_FOUND` |

**Notes:**
- On success it calls `dibaso_workflows.control.approve_task`, the same code as
  `POST /v1/workflow-tasks/{task_id}/approve`. That writes the decision to the
  task's `output_json` (`decision`, `reason`, `evidence_ref`, `decided_by`,
  `decided_at`, `channel: "mcp"`), appends `TASK_APPROVED` (with
  `channel: "mcp"` in `data_json`), comments on the run thread, and resumes the
  run, so downstream gateways see the decision immediately.
- There is intentionally no MCP `reject_task`. Any future deciding tool must
  sit behind the same gate.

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

**Errors:** `MCP_RUN_NOT_FOUND`.

**Notes:**
- In one transaction it increments `run_revision` and sets the run to
  `RUNNING`, marks the node's existing task instances `CANCELED` (unless already
  `CANCELED`/`ABORTED`), and queues a fresh task as the node's next
  `iteration`.
- Appends a `RUN_REWOUND` event. Same code path as
  `POST /v1/workflow-runs/{run_id}/rewind`.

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

**Errors:** `MCP_RUN_NO_THREAD` (run not found, or it has no collaboration thread).

**Notes:**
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

- [docs/architecture/mcp_task_approval_gate.md](../architecture/mcp_task_approval_gate.md): why `approve_task` is opt-in
- [docs/mcp/README.md](README.md)
- [docs/mcp/resource_catalog.md](resource_catalog.md)
- [docs/mcp/prompt_catalog.md](prompt_catalog.md)
- [apps/mcp_server/README.md](../../apps/mcp_server/README.md)
- [docs/examples/customer_master_data_stewardship.md](../examples/customer_master_data_stewardship.md)
