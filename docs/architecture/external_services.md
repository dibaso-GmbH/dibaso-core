# External Services Architecture

**Audience:** humans and AI agents
**Last reviewed:** 2026-03-25

## Overview

dibaso-core is an **open-source ERP framework** that integrates with **external proprietary services**
for capabilities the framework does not own. This document describes the boundary model that keeps
the OSS framework clean while enabling rich integrations.

## Framework vs. Proprietary Split

| Concern | Owned by | Location |
|---------|----------|----------|
| Master data, composition, query catalog | dibaso-core (OSS) | `libs/`, `apps/` |
| RAG, semantic search, document ingestion | ORPRA.AI Enterprise Core (proprietary) | External service |
| Ontology engine (future) | dibaso-core (OSS, deferred) | `libs/` (Phase 3.5) |

## Boundary Pattern

Every external service integration follows the same four-layer pattern:

```
┌─────────────────────┐
│    Contracts Lib    │  Pure Pydantic DTOs — no transport logic
│  (libs/dibaso_*_    │
│   contracts)        │
├─────────────────────┤
│    Typed Client     │  httpx client with resilience (retry, circuit, deadline)
│  (libs/dibaso_*_    │  Propagates x-request-id, traceparent
│   client)           │
├─────────────────────┤
│    Mock Service     │  Contract-compliant stub for dev/CI
│  (apps/mocks/*)     │  Deterministic seed data
├─────────────────────┤
│  Optional Gateway   │  Infrastructure-layer proxy (audit, rate-limit)
│  (apps/*_gateway)   │  Delegates to the typed client
└─────────────────────┘
```

## Service Availability

The `ServiceRegistry` in `libs/dibaso_common/src/dibaso_common/service_availability/`
provides a generic mechanism for tracking external service health:

1. **Register** a `ServiceDescriptor` at app startup
2. **Probe** health and capabilities via `registry.probe(service_id)`
3. **Gate features** with `@require_service(service_id)` or `is_feature_available()`
4. **Cache** results with configurable TTL (default: 60s)

Adding a new external service requires only registering a new `ServiceDescriptor` — no
service-specific code in the registry itself.

## Routing Model

Apps call the typed client directly. The base URL determines the target:

| Environment | `DIBASO_ENTERPRISE_CORE_BASE_URL` |
|-------------|----------------------------------|
| Local dev (mock) | `http://enterprise-core-mock:8055` |
| Local dev (gateway) | `http://enterprise-core-gateway:8040` |
| Production (direct) | `https://enterprise-core.example.com` |

The gateway is **optional infrastructure** — switching between direct and gateway-routed
access requires only changing the URL, not the code.

## Current Integrations

### Enterprise Core (ORPRA.AI)

- **Contracts:** `libs/dibaso_enterprise_core_contracts`
- **Client:** `libs/dibaso_enterprise_core_client`
- **Mock:** `apps/mocks/enterprise_core_mock`
- **Gateway:** `apps/enterprise_core_gateway`
- **Capabilities:** search, ingest, evidence, semantic_search
- **Config prefix:** `DIBASO_ENTERPRISE_CORE_*`

## Adding a New External Service

1. Create `libs/dibaso_<service>_contracts` — Pydantic DTOs
2. Create `libs/dibaso_<service>_client` — typed httpx client
3. Create `apps/mocks/<service>_mock` — contract-compliant mock
4. Register workspace members in root `pyproject.toml`
5. Register `ServiceDescriptor` in each consuming app's lifespan
6. Add contract-compliance tests in `tests/contracts/`
7. (Optional) Create a gateway in `apps/<service>_gateway`

## Related

- [Enterprise Core Integration Guide](enterprise_core_integration.md)
- [Local Development with Mocks](../development/external_services_local_dev.md)
