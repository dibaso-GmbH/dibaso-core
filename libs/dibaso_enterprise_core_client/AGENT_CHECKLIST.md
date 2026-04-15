# dibaso_enterprise_core_client — AGENT CHECKLIST

**Audience:** AI agents first, humans second
**Last reviewed:** 2026-03-25

## Purpose

Guard rails for changes to the Enterprise Core typed client — the canonical way
for dibaso-core applications to access the external Enterprise Core service.

## Read before changing anything
- `libs/dibaso_enterprise_core_client/README.md`
- `libs/dibaso_enterprise_core_contracts/README.md`
- `docs/architecture/external_services.md`

## Required outputs for non-trivial changes
- Update contract-compliance tests if request/response shapes change
- Verify resilience behavior (retry, circuit breaker, deadline)
- Update mock service if new endpoints are added

## Never do this
- Implement RAG logic, embedding, or corpus management in the client
- Bypass resilience primitives from `dibaso_ai_runtime`
- Reinvent retry, circuit breaker, or deadline logic
- Hardcode URLs — always use `EnterpriseCoreConfig`
- Drop `x-request-id` or `traceparent` propagation

## See also

- `libs/dibaso_enterprise_core_contracts/README.md` — contracts consumed by this client
- `apps/mocks/enterprise_core_mock/README.md` — contract-compliant mock service
