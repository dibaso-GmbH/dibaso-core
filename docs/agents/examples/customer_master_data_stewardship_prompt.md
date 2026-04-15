# Customer Master Data Stewardship — Prompt Examples

> **Audience:** AI agents, contributors | **Last reviewed:** 2026-03-19

## Purpose

Provide ready-to-use prompt examples for the customer master data stewardship workflow — the primary Phase 1 flagship. These examples cover human chat usage, agent API calls, and MCP tool invocation.

---

## Human chat examples (agent_api)

### Clean create
```
Create new contact Rainer Meyer, Rhonestrasse 14, 1204 Genf, CH
```

Expected: `status: completed`, `outcome: CREATED_NEW_PARTY_NEW_LOCATION`

### Duplicate trigger
```
Create new contact Rainer Meyer, Bahnhofstrasse 1, 8001 Zürich, CH
```

If "Rainer Meyer" already exists at a different address:
Expected: `status: awaiting_user_confirmation`, options: `[create_new_at_new_location, cancel]`

### Resolve duplicate
```json
POST /v1/examples/master-data/chat/resolve
{
  "response_id": "<response_id from above>",
  "decision": "create_new_at_new_location"
}
```

Expected: `status: completed`, `outcome: CREATED_NEW_PARTY_NEW_LOCATION`

---

## Direct API examples (core_api)

### Create contact
```bash
curl -X POST http://localhost:8010/v1/examples/master-data/contacts \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token>" \
  -d '{
    "first_name": "Rainer",
    "last_name": "Meyer",
    "street_line": "Rhonestrasse 14",
    "postal_code": "1204",
    "city": "Genf",
    "country_code": "CH"
  }'
```

---

## MCP tool examples (mcp_server)

### Search contacts
```json
{
  "tool": "customer_search",
  "arguments": {
    "query": "Meyer Genf"
  }
}
```

### Preview create (dry-run)
```json
{
  "tool": "customer_preview_create",
  "arguments": {
    "first_name": "Rainer",
    "last_name": "Meyer",
    "street_line": "Rhonestrasse 14",
    "postal_code": "1204",
    "city": "Genf",
    "country_code": "CH"
  }
}
```

### Commit create (after preview confirmed)
```json
{
  "tool": "customer_commit_create",
  "arguments": {
    "first_name": "Rainer",
    "last_name": "Meyer",
    "street_line": "Rhonestrasse 14",
    "postal_code": "1204",
    "city": "Genf",
    "country_code": "CH"
  }
}
```

### Resolve duplicate
```json
{
  "tool": "customer_resolve_duplicate",
  "arguments": {
    "response_id": "<response_id>",
    "decision": "create_new_at_new_location"
  }
}
```

---

## Expected evidence in all paths

Every successful response includes:
- `normalized_address` — the address after normalization
- `address_hash` — deterministic hash for address dedup
- `name_key` — normalized full name for person dedup
- `normalizer_backend` — which normalizer was used (rust or python)

For HITL paths, additional evidence:
- `response_id` — links to `workflow.hitl_request`
- `decision` — the human/agent resolution
- `decided_by` / `decided_at` — audit trail

## Related docs

- `docs/examples/customer_master_data_stewardship.md` — full workflow contract
- `ROADMAP.md` — current phase status and roadmap
