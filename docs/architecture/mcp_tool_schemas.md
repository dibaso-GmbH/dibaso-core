# MCP Tool Schemas — Customer Master-Data Stewardship

> Phase 1 MCP tool contract for the flagship customer master-data stewardship workflow.

## Overview

The `mcp_server` exposes four tools that let MCP-compatible AI agents and clients
drive the same customer stewardship workflow available through the chat and REST
APIs.  All tools respect tenant-scoped RLS and propagate `request_id` /
`trace_id` for end-to-end observability.

## Tools

### `customer_search`

Search contacts by name and/or city.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| **Input** | | | |
| `query` | `str` | yes | Free-text search query (name, city) |
| **Output** | | | |
| `matches` | `list[object]` | — | List of matching contacts |
| `matches[].party_id` | `str (uuid)` | — | Unique contact identifier |
| `matches[].first_name` | `str` | — | First name |
| `matches[].last_name` | `str` | — | Last name |
| `matches[].city` | `str` | — | City |
| `matches[].score` | `float` | — | Relevance score (0-1) |

**Errors:** `400` if `query` is empty; `503` if DB pool unavailable.

---

### `customer_preview_create`

Dry-run a contact creation to detect duplicates and normalize the address before
committing.  Returns the outcome the system _would_ produce without persisting.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| **Input** | | | |
| `first_name` | `str` | yes | Contact first name |
| `last_name` | `str` | yes | Contact last name |
| `street_line` | `str` | yes | Street address |
| `postal_code` | `str` | yes | Postal code |
| `city` | `str` | yes | City |
| `country_code` | `str` | yes | ISO 3166-1 alpha-2 |
| **Output** | | | |
| `outcome` | `str` | — | One of `created`, `merged`, `duplicate_requires_review`, `existing_match` |
| `party_id` | `str \| null` | — | ID of the existing match (if any) |
| `normalized_address` | `object` | — | Normalized address fields |
| `duplicates` | `list[object]` | — | Candidate duplicates (when `duplicate_requires_review`) |

**Errors:** `422` for missing/invalid fields; `503` if DB pool unavailable.

---

### `customer_commit_create`

Persist a contact creation.  Uses the same deterministic `create_or_merge_contact`
logic as the REST and chat paths.  If duplicates are found, returns a HITL
`response_id` for later resolution.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| **Input** | | | |
| `first_name` | `str` | yes | Contact first name |
| `last_name` | `str` | yes | Contact last name |
| `street_line` | `str` | yes | Street address |
| `postal_code` | `str` | yes | Postal code |
| `city` | `str` | yes | City |
| `country_code` | `str` | yes | ISO 3166-1 alpha-2 |
| **Output** | | | |
| `status` | `str` | — | `created`, `merged`, `awaiting_user_confirmation`, `existing_match` |
| `party_id` | `str \| null` | — | New or existing party ID |
| `response_id` | `str \| null` | — | HITL review ID (if `awaiting_user_confirmation`) |
| `message` | `str` | — | Human-readable description |
| `request_id` | `str \| null` | — | Correlation request ID |
| `trace_id` | `str \| null` | — | Correlation trace ID |

**Errors:** `422` for missing/invalid fields; `503` if DB pool unavailable.

---

### `customer_resolve_duplicate`

Resolve a pending HITL duplicate review.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| **Input** | | | |
| `response_id` | `str` | yes | HITL review response ID |
| `decision` | `str` | yes | `create_new_at_new_location` or `cancel` |
| **Output** | | | |
| `status` | `str` | — | `created` or `cancelled` |
| `party_id` | `str \| null` | — | New party ID (if created) |
| `message` | `str` | — | Human-readable description |
| `request_id` | `str \| null` | — | Correlation request ID |
| `trace_id` | `str \| null` | — | Correlation trace ID |

**Errors:** `404` if `response_id` unknown or already resolved; `422` invalid decision.

---

## Observability

All tools emit:
- Structured log line per invocation
- `request_id` + `trace_id` in response payload (populated from request context)
- `mcp_tool_calls_total{tool=…}` Prometheus counter
- OpenTelemetry span if traceparent propagated

## Security

- Tenant isolation: Each tool runs inside a tenant-scoped RLS connection
- Auth: MCP security context extracted via `mcp_server` middleware from the
  calling client's bearer token

## Related docs

- [Workflow contract](../../docs/examples/customer_master_data_stewardship.md)
- [Prompt examples](../../docs/agents/examples/customer_master_data_stewardship_prompt.md)
- [MCP server source](../../apps/mcp_server/src/mcp_server/main.py)
