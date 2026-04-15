# RELEASE_NOTES

## v0.2.3 — Phase 1 sign-off
**Date:** 2026-03-20

This release completes the Phase 1 sign-off plan. All 5 workstreams (A–E), 17 tasks, and 22 checklist items pass.

### Phase 1 execution summary

**Flagship workflow (Workstream A)**
- Customer Master Data Stewardship exercised end-to-end across UI, API, and MCP
- 4 MCP tools implemented: `customer_search`, `customer_preview_create`, `customer_commit_create`, `customer_resolve_duplicate`
- HITL ambiguity path: 3 backend endpoints + Svelte 5 task page with loading/error states
- Full workflow contract and MCP tool schema documentation

**Observability + AI runtime (Workstream B)**
- Span-level value redaction, HITL metrics, `db.rls.bind` span, SSR request-ID generation
- 5 Prometheus alerts, 2 Grafana dashboards (14 panels total)
- AI-runtime resilience: structured retry logging/spans, fallback logging, streaming cancellation, config validation
- Full observability and AI-runtime architecture documentation

**Backend consistency (Workstream C)**
- Runtime-contract table in all 6 backend service READMEs
- Observability-requirements section in all 8 AGENT_CHECKLIST files
- Audit trace retrieval helpers for report_job and hitl_request

**Resilience and load (Workstream D)**
- Offline mock verified (7 modes), integration tests strengthened (retry, streaming, metrics, circuit breaker, redaction)
- Bounded load tests with documented thresholds
- New `test_error_envelope_redaction.py`

**Documentation (Workstream E)**
- ROADMAP.md, README.md, AGENT_CHECKLIST_INDEX.md refreshed
- Sign-off report: `docs/history/PHASE1_SIGNOFF_REPORT.md`
- All sign-off checklist items marked complete in PHASE1_SIGNOFF_PLAN.md

### Planning work (earlier in v0.2.3)
- added `docs/history/PHASE1_SIGNOFF_PLAN.md` (moved from docs/maintenance/)
- updated `ROADMAP.md` so Phase 1 explicitly references the sign-off plan
- linked architecture, testing, and agent docs to the sign-off plan

## Historical notes
- `v0.2.2` focused on broad README / AGENT_CHECKLIST refresh work
- `v0.1.0` remains the Phase 0 sign-off anchor
- older internal milestone-style archives may map to `v0.0.x` but are not the current source of truth for roadmap status
