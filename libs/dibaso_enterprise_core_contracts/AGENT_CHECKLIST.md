# dibaso_enterprise_core_contracts — AGENT CHECKLIST

**Audience:** AI agents first, humans second
**Last reviewed:** 2026-03-25

## Purpose

Guard rails for changes to the Enterprise Core contracts package — the public typed
interface for the external ORPRA.AI Enterprise Core RAG service boundary.

## Read before changing anything
- `libs/dibaso_enterprise_core_contracts/README.md`
- `docs/architecture/external_services.md`

## Required outputs for non-trivial changes
- Update the mock service if response shapes change
- Update contract-compliance tests in `tests/contracts/`
- Keep models pure Pydantic — no HTTP or transport logic

## Never do this
- Add HTTP client logic, httpx imports, or transport concerns
- Add proprietary RAG algorithms or embedding logic
- Break backward compatibility without updating all consumers
- Add fields that leak internal Enterprise Core implementation details

## See also

- `libs/dibaso_enterprise_core_client/README.md` — typed client consuming these contracts
- `apps/mocks/enterprise_core_mock/README.md` — contract-compliant mock service
