# PHASE1_SIGNOFF_PLAN

**Last updated:** 2026-03-20  
**Repository baseline:** `dibaso-core v0.2.3`  
**Audience:** humans and AI agents  
**Scope:** define exactly what must be completed to sign off **Phase 1 — Headless deterministic core + MCP MVP**.

> **Status:** All sign-off checklist items (Section 5) are **complete**. See the sign-off report at `docs/maintenance/PHASE1_SIGNOFF_REPORT.md`.

---

## 1. Phase 1 objective

Phase 1 is signed off when the public framework can convincingly demonstrate a **headless, deterministic, observable, agent-enabled business platform** that is safe to extend and easy for developers to evaluate locally.

The sign-off target is **not** “all framework ideas implemented”. It is:

1. a **polished public flagship workflow** that works end-to-end,
2. a **credible MCP / API developer story**,
3. **full completion of the observability + AI-runtime execution plan** relevant to the public MVP,
4. **broader consistency across backend services**,
5. **resilience and load validation** strong enough for a public framework release.

---

## 2. Chosen flagship workflow

### Primary flagship
**Customer Master Data Stewardship**

This is the primary Phase 1 flagship because it is already closest to the current public examples and exercises the framework in a way that is useful, safe, and highly demonstrative.

It must show all of the following in one coherent story:

- user starts from the UI shell or MCP
- request resolves through session/auth/tenancy correctly
- deterministic APIs and metadata-driven UI are exercised
- optional AI assistance is used through the shared runtime
- evidence and correlation IDs exist end-to-end
- HITL can be demonstrated where ambiguity exists
- the result is observable, testable, and replayable

### Secondary/stretch workflow
**Prompt-to-Extension Delivery**

This remains the best candidate for Phase 2 hardening. It may still be demonstrated in Phase 1 as a supporting example, but it should not be the sign-off blocker for Phase 1.

---

## 3. Required outcomes for Phase 1 sign-off

### 3.1 Headless deterministic core
The following must be true:
- `core_api` is the authoritative source of deterministic business truth for public examples
- `agent_api` can orchestrate at least one public workflow cleanly
- `mcp_server` exposes a coherent public tool surface rather than only scattered examples
- `knowledge_service` participates where needed for evidence retrieval or document-backed lookup

### 3.2 Public flagship workflow
The primary flagship must be executable by:
- browser UI (`apps/ui_shell`)
- direct API invocation
- MCP client

It must have:
- a documented happy path
- at least one ambiguity / review path
- reproducible local setup
- end-to-end tests

### 3.3 Observability + AI runtime
The shared observability and AI-runtime execution plan must be completed to the level required for the public MVP:
- request correlation
- structured JSON logs
- traces with meaningful spans
- `/metrics` for all backend services
- redaction of sensitive data
- AI runtime deadlines/retries/circuit/concurrency/fallback where applicable
- mock/offline testing path

### 3.4 Backend consistency
All major backend services in the public repo must follow the same baseline patterns for:
- startup/lifespan
- health endpoints
- metrics endpoint
- request correlation
- logging
- tracing
- security context handling where applicable

### 3.5 Resilience and load validation
The public MVP must prove it can tolerate and surface failure conditions predictably:
- upstream AI timeout
- upstream 429 / 5xx
- malformed AI response
- streaming interruption (if streaming is enabled)
- request correlation under failure
- basic concurrent request/load checks

---

## 4. Workstreams

## Workstream A — Flagship workflow productization

### Goal
Turn the currently fragmented customer master-data examples into a single polished public workflow.

### Must include
1. deterministic customer lookup / create / enrich path
2. optional AI-assisted ambiguity handling
3. evidence bundle / request correlation visibility
4. MCP entry point
5. UI shell path
6. clear docs and local how-to

### Components involved
- `apps/core_api`
- `apps/agent_api`
- `apps/mcp_server`
- `apps/ui_shell`
- `libs/dibaso_examples`
- `libs/dibaso_testkit`

### Deliverables
- one documented flagship flow doc in `docs/examples/`
- one integration/E2E suite covering the flow
- one MCP usage example
- one UI usage example

### Exit criteria
- a new developer can run the workflow locally from docs
- the workflow passes automated tests in CI
- the workflow emits trace/log/evidence artifacts

---

## Workstream B — Observability + AI-runtime completion

### Goal
Close the remaining gaps from the observability/AI-runtime execution plan.

### Must include
1. complete request context propagation
2. redaction contract completion
3. domain-level spans
4. metrics contract coverage
5. AI runtime policy completion (deadline/retry/circuit/concurrency/fallback)
6. streaming resilience where applicable

### Components involved
- `libs/dibaso_common/src/dibaso_common/observability`
- `libs/dibaso_ai_runtime`
- `apps/core_api`
- `apps/agent_api`
- `apps/knowledge_service`
- `apps/mcp_server`
- `apps/worker`
- `apps/edge_orchestrator`

### Deliverables
- completed implementation of the Phase 1 observability/runtime YAML plan
- contract tests for logs/metrics/redaction/errors
- dashboards/alerts at least good enough for local + CI sanity

### Exit criteria
- no major YAML gap remains that affects the flagship workflow
- all backend services expose `/metrics`
- AI runtime demo path is resilient and fully test-covered at the intended MVP scope

---

## Workstream C — Backend consistency

### Goal
Make the service layer feel intentional rather than uneven.

### Must include
- consistent middleware usage
- consistent health endpoints
- consistent tracing/logging init
- consistent error envelope behavior
- consistent request ID / traceparent propagation rules

### Deliverables
- service consistency checklist completed across:
  - `core_api`
  - `agent_api`
  - `mcp_server`
  - `knowledge_service`
  - `worker`
  - `edge_orchestrator`

### Exit criteria
- a contributor can move between services without changing mental model
- operational behavior is documented once and reflected everywhere

---

## Workstream D — Resilience and load validation

### Goal
Move from “works in a demo” to “credible under failure and concurrency.”

### Must include
- offline AI mock with error modes
- retry/fallback/circuit tests
- metrics shape tests
- basic load/stress validation for the flagship workflow and AI demo path

### Deliverables
- `tests/load/` scenarios for MVP-critical paths
- integration tests for AI failure handling
- a short load-validation summary in docs

### Exit criteria
- public MVP can demonstrate controlled failure handling
- observability outputs remain useful under stress

---

## 5. Detailed sign-off checklist

### Phase 1 can be signed off only if ALL of the following are true

#### A. Public flagship workflow
- [x] One primary workflow selected and fully documented
- [x] UI path works end-to-end
- [x] API path works end-to-end
- [x] MCP path works end-to-end
- [x] ambiguity/review path exists where appropriate
- [x] deterministic result path is tested

#### B. Observability + AI runtime
- [x] request/trace correlation complete
- [x] sensitive values are redacted by default
- [x] `/metrics` available on all backend services
- [x] AI runtime policy behavior implemented at MVP-required scope
- [x] observability/AI-runtime tests cover the documented failure modes

#### C. Backend consistency
- [x] all backend services follow the same startup/middleware/metrics conventions
- [x] docs accurately describe those conventions
- [x] no major service is still on an older observability pattern

#### D. Resilience/load
- [x] retry/fallback/circuit behavior tested
- [x] at least one bounded load scenario exists
- [x] failure cases emit useful logs/traces/metrics

#### E. Documentation and developer experience
- [x] root README describes the flagship and how to run it
- [x] ROADMAP reflects the real sign-off state
- [x] component READMEs mention their role in Phase 1 sign-off
- [x] docs/testing points to the correct validation suites

---

## 6. Readme files that must stay aligned with Phase 1 sign-off

### Root / governance docs
- `README.md`
- `ROADMAP.md`
- `CHECKLIST_INDEX.md`
- `RELEASE_NOTES.md`
- `docs/maintenance/README_REMEDIATION_PLAN.md`
- `docs/testing/README.md`
- `docs/architecture/README.md`
- `docs/agents/README.md`

### Service docs
- `apps/core_api/README.md`
- `apps/agent_api/README.md`
- `apps/mcp_server/README.md`
- `apps/knowledge_service/README.md`
- `apps/worker/README.md`
- `apps/ui_shell/README.md`
- `apps/edge_orchestrator/README.md`

### Library docs
- `libs/dibaso_common/README.md`
- `libs/dibaso_common/src/dibaso_common/observability/README.md`
- `libs/dibaso_ai_runtime/README.md`
- `libs/dibaso_testkit/README.md`

### Example docs
- flagship workflow docs under `docs/examples/`
- relevant example extension READMEs if they are part of the public story

---

## 7. Explicit non-goals for Phase 1 sign-off

The following are **not** required to sign off Phase 1:

- full Collaboration Core completion
- Wasm Skills runtime implementation
- full extension activation runner maturity
- full rollback/deactivation lifecycle
- production-grade vertical domain packs
- robotics edge production implementation

These belong to later phases and should not block Phase 1 if the headless deterministic core + public MVP story is otherwise complete.

---

## 8. Recommended sequencing

1. close the remaining observability/runtime gaps
2. choose and harden the primary flagship workflow
3. align all backend services to the same baseline
4. complete resilience/load validation
5. refresh READMEs and roadmap status
6. perform sign-off review

---

## 9. Evidence required for sign-off

A Phase 1 sign-off proposal should include:
- one demo script or walkthrough for the flagship
- CI results for the relevant integration/load suites
- evidence that observability/runtime contracts pass
- updated docs/README references
- clear release notes summarizing what changed

---

## 10. Date log

- **2026-03-19:** Initial detailed Phase 1 sign-off plan added to the public repo based on current roadmap status, observability/runtime gap analysis, and public flagship workflow candidate review.
- **2026-03-20:** Phase 1 sign-off execution completed across all 5 workstreams (A–E). All 22 checklist items in Section 5 now pass. Key deliverables: 4 MCP tools implemented; HITL endpoints and task-page UI wired; span-level redaction; HITL metrics; 5 Prometheus alerts; Grafana dashboards populated; AI-runtime resilience (retry, fallback, circuit breaker, streaming cancellation, config validation); 6 service Runtime-contract tables; observability requirements in all AGENT_CHECKLIST files; bounded load tests; full observability documentation; sign-off report written.
