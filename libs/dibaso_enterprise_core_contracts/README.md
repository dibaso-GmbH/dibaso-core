# dibaso_enterprise_core_contracts

**Audience:** humans and AI agents
**Last reviewed:** 2026-05-28

## Purpose

Public typed contracts (Pydantic models) for the **Enterprise Core** external service boundary.
These models define the data shapes exchanged between dibaso-core applications and the external
ORPRA.AI Enterprise Core RAG service.

## Classification

| Field | Value |
|-------|-------|
| `implementation_scope` | `public_contract` |
| `implementation_status` | `implemented_in_repo` |

## What lives here

- Request/response DTOs for search, document ingestion, and evidence retrieval
- Capability probe models
- Boundary error types (`EnterpriseCoreBoundaryError` and subclasses, `code` = AppError code)
- Service version and health response models

## What does NOT live here

- HTTP transport logic (that belongs in `dibaso_enterprise_core_client`)
- Proprietary RAG algorithms or embedding logic (those belong to ORPRA.AI Enterprise Core)
- Gateway routing or proxy logic (that belongs in `enterprise_core_gateway`)

## Usage

```python
from dibaso_enterprise_core_contracts import (
    SearchRequest,
    SearchResponse,
    DocumentIngestRequest,
    DocumentIngestResponse,
)
```

## Related docs

- `libs/dibaso_enterprise_core_client` — typed client consuming these contracts
- `apps/enterprise_core_gateway` — optional gateway facade
- `apps/mocks/enterprise_core_mock` — contract-compliant mock service
