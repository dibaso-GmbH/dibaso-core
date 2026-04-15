# MCP Tool Catalog

**Audience:** developers, integrators, AI agents  
**Last reviewed:** 2026-03-20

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
