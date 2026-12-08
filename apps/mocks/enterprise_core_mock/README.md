# enterprise_core_mock

**Audience:** humans and AI agents
**Last reviewed:** 2026-05-28

## Purpose

Contract-compliant mock of the external **ORPRA.AI Enterprise Core** RAG service.
This mock simulates the Enterprise Core API for local development and CI testing,
returning deterministic responses that match the public contract DTOs.

## Classification

| Field | Value |
|-------|-------|
| `implementation_scope` | `public_mock` |
| `implementation_status` | `implemented_in_repo` |

## What this is

A **contract simulator** — not production logic. It returns seed data that aligns
with the Customer Master Data Stewardship flagship flow for example-driven testing.

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| GET | `/version` | Service version |
| GET | `/v1/capabilities` | Available capabilities |
| POST | `/v1/search` | Search documents |
| POST | `/v1/documents/ingest` | Ingest document |
| GET | `/v1/evidence/{document_id}` | Retrieve evidence |
| POST | `/v1/rag/answer` | vLLM answer grounded in DB context (`DATABASE_URL`, optional `X-Tenant-Id`) |
| POST | `/v1/rag/refine` | vLLM query refinement using the `mdm` schema |

## Error modes

Use the `X-Mock-Error-Mode` header on any `/v1/*` route to simulate failures:

| Mode | Behavior |
|------|----------|
| `timeout` | Returns after 30s delay |
| `unavailable` | Returns 503 |
| `capability_denied` | Returns 403 with capability denied error |

## Port

8055 (avoids conflict with edge-gateway on 8050)

## Running locally

```bash
uvicorn enterprise_core_mock.main:app --host 0.0.0.0 --port 8055
```

## Never do this

- Implement actual RAG algorithms, embedding, or corpus storage
- Use this mock in production
- Add proprietary business logic

## Related docs

- `libs/dibaso_enterprise_core_contracts/README.md` — contracts this mock implements
- `libs/dibaso_enterprise_core_client/README.md` — typed client that consumes these contracts
- `apps/enterprise_core_gateway/README.md` — optional gateway facade
