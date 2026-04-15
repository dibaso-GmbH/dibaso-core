# enterprise_core_mock — AGENT CHECKLIST

**Audience:** AI agents first, humans second
**Last reviewed:** 2026-03-25

## Purpose

Guard rails for the Enterprise Core mock service — a contract simulator for
dev/test, not production logic.

## Read before changing anything
- `apps/mocks/enterprise_core_mock/README.md`
- `libs/dibaso_enterprise_core_contracts/README.md`

## Never do this
- Implement actual retrieval, embedding, or ranking algorithms
- Add proprietary Enterprise Core business logic
- Use this mock in any production deployment
- Return responses that don't match contract DTOs

## See also

- `libs/dibaso_enterprise_core_contracts/README.md` — contracts this mock implements
- `apps/enterprise_core_gateway/README.md` — optional gateway facade
