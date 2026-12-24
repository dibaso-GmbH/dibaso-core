# ROADMAP

**Last updated:** 2026-12-24  
**Repository baseline:** `dibaso-core v0.2.3`

This roadmap is the **current source of truth** for implementation phases in the public `dibaso-core` repository.

## Strategic North Star

The north star, its measure and the current status are defined once, in [README.md](README.md#north-star): the clerk work of a company runs with no clerk. AI agents and robots do the steps, deterministic gates decide, and a person decides only the cases that the data does not prove. The framework must be easy to adapt and to change, data security is very important, and no change or upgrade breaks production.

[_devel/213_clerk_work_with_no_clerk.yaml](_devel/213_clerk_work_with_no_clerk.yaml) gives three lanes and their sequence. The owner approved it on 2026-12-24:

- **Process:** one clerk process at a time runs end to end with its measure. The first is the inbound e-invoice ([_devel/198_e_rechnung.yaml](_devel/198_e_rechnung.yaml)); see "Business content" below.
- **Claim:** no upgrade breaks a customer change ([_devel/211_upgrade_safe_customer_change.yaml](_devel/211_upgrade_safe_customer_change.yaml)).
- **Framework:** Rust becomes optional, and the UI becomes static files with a login ([_devel/208_optional_rust_accelerator.yaml](_devel/208_optional_rust_accelerator.yaml), [_devel/209_static_ui_and_login.yaml](_devel/209_static_ui_and_login.yaml)).

The loop, in which a plain-language request becomes an agent-authored extension (Phase 0), is a later stage of plan 213. Its open steps are in [_devel/196_parked_backlog.yaml](_devel/196_parked_backlog.yaml).

> The current repository state is the **baseline** for all future work. Historical Phase 0 (Foundation and packaging) and Phase 1 (Headless deterministic core + MCP MVP) are complete and archived in `docs/history/`. Active phases below start from what is not yet finished.

---

## Current Repository Baseline

The repository already contains a functioning public framework slice that is the starting point for all future work. This baseline is **not** a numbered phase — it is the current status quo.

**What the baseline includes:**
- Deterministic CRUD APIs (`core_api`) with Alembic migrations
- Agent orchestration: `agent_api` prompt-to-preview flows with HITL, plus agentic `ai_step` / `agent_tool` steps in the native workflow engine (`libs/dibaso_workflows`)
- MCP server with tool schemas for the flagship workflow
- Dynamic SvelteKit UI shell with metadata-driven rendering
- Core Composition Framework with activation runner, test gates, and snapshot tracking
- Extension/bundle examples (Customer Master Data Stewardship)
- Shared observability baseline: request/trace correlation, structured logging, Prometheus metrics, Grafana dashboards
- AI-runtime resilience: retry, circuit-breaker, fallback, streaming, deadline
- External-service boundary pattern: contracts, typed client, mock, gateway facade, service-availability abstraction
- Query catalog: compiled read contracts, column/relationship introspection, join-safety validation
- Release pipeline, CI gating, packaging verification
- 6 backend services with standardised Runtime-contract tables and Observability-requirements sections

**Historical sign-off records:** `docs/history/`

---

## Active Phases

### Phase 0 — Extension Lifecycle Completion  
**Status:** 🟡 In progress  
**Current maturity:** substantially implemented, hardening in progress

**North-star outcome:** AI agents can author extension capsules and tests, but only deterministic platform gates can promote those capsules into production.

Scope:
- extension package model
- bundle manifests
- conflict detection and ordering
- metadata/UI/MCP diffs
- dynamic SvelteKit shell
- list/card metadata APIs
- extension preview → test → activate lifecycle
- deactivation/rollback semantics
- query-catalog adoption across extensions
- standard suite execution and validation gates
- AI-agent extension authoring boundary
- policy-as-code admission for extension capsules
- hermetic preview environments with required-mode extension-owned e2e tests
- platform-owned conformance and abuse-case suites
- trusted artifact registry, SBOM/provenance, signatures, staged activation, quarantine, and rollback

**Current state (as of 2026-03-25)**
- Core Composition Framework exists with activation runner, test gates, snapshot tracking
- Multiple extension and bundle examples exist
- SvelteKit dynamic UI shell with metadata-driven list/card rendering
- Activation runner: migrations, test gate, snapshot publishing, state transitions (PENDING_REVIEW → APPLYING → ACTIVE/FAILED)
- Activation observability: spans, Prometheus metrics, structured logging
- Query catalog: compiled snapshot-aware read contracts, column/relationship introspection, YAML specs, join-safety validation, CLI tooling; compiled and stored but not yet used at runtime

**Remaining gaps**
- the loop is not closed: the live activation path (`POST /v1/extensions/activate`) runs admission, the artifact check, the approval workflow, migrations and snapshot publication; nothing builds or signs a capsule, so production denies every activation and development needs `DIBASO_EXTENSION_DEV_MODE=1`; the authoring boundary, hermetic preview runner, promotion test gate, canary/quarantine controls and per-tenant snapshot service are tested libraries that this path does not call yet, and no agent authors an extension from a request (open steps in `_devel/196_parked_backlog.yaml`, stage S3 of plan 213)
- dynamic filter DSL is not complete
- query-catalog adoption in remaining extensions

Status per pipeline step: [docs/development/extension-authoring.md](docs/development/extension-authoring.md).

**Change log**
- **2026-03-19:** Started based on the implemented composition framework, extension examples, and dynamic UI shell.
- **2026-03-25:** Renumbered from historical Phase 2 to Phase 0 during roadmap baseline reset.
- **2026-05-29:** North star clarified: Phase 0 is the production safety lane for AI-authored extensions.
- **2026-05-30:** Production-safety gates (authoring boundary, admission, preview, artifact verifier, lifecycle, snapshot consistency, red-team) implemented and tested; the consolidating plan was archived.
- **2026-12-09:** Status corrected: the gates are tested libraries, and only admission and the approval workflow are in the live activation path (plan 195).

---

### Phase 1 — Collaboration Foundation  
**Status:** ✅ Complete  
**Current maturity:** full foundation implemented

Scope:
- groups and memberships (`collab.group`, `collab.group_membership`)
- threads, comments, and annotations (`collab.thread`, `collab.comment`, `collab.annotation`)
- resource linking and visibility scopes (`collab.resource_link`)
- notification events and inbox (`collab.notification_event`, `collab.notification_inbox`)
- realtime delivery via SSE (Server-Sent Events)
- background delivery via Web Push (PWA)
- internal vs external collaboration boundary (principal boundary)

**Delivered (as of 2026-03-26)**
- full collaboration data model: 10 tables across `collab` and `platform` schemas
- `libs/dibaso_collaboration` — shared library with models, services, authorization, and visibility scopes
- `core_api` hosts `/v1/collab/*` routes (threads, comments, annotations, inbox, SSE stream)
- `job_worker` handles fan-out, push delivery, and cleanup via `collaboration_jobs.py`
- `ui_shell` integrates `NotificationCenter`, `ThreadPanel`, and `AnnotationSidebar`
- 6 visibility scopes with internal/external principal boundary and RLS
- SSE for live updates; Web Push for background delivery
- event envelope integration via `dibaso_common.eventing`
- 71 unit tests passing

**Change log**
- **2026-03-19:** Started based on collaboration push/PWA substrate work.
- **2026-03-25:** Renumbered from historical Phase 3 to Phase 1 during roadmap baseline reset.
- **2026-03-26:** Marked complete — full collaboration foundation implemented via 006 plan execution.

---

### Phase 1.5 — Business Workflow Module  
**Status:** ✅ Complete  
**Current maturity:** full module implemented

Scope:
- YAML-defined DAG-based workflow engine (`libs/dibaso_workflows`)
- 5 `workflow.biz_*` tables with RLS and immutability triggers
- Compiler (Kahn's topological sort), pure-function runtime, CEL gateway evaluation
- Pluggable executor model (human_form, agent_tool, system_step, robot_call stub, external_call)
- Scheduler with `SELECT FOR UPDATE SKIP LOCKED` task claiming
- Notification integration via collaboration substrate
- 10 REST API endpoints on `core_api`
- 3 background job loops on `job_worker` (trigger, ready-task, timeout sweeper)
- 6 MCP tools for AI agent access
- 2 UI pages (workflow list, run detail)
- 2 example workflows (product development, customer dedupe)
- 45 unit tests passing

**Delivered (as of 2026-03-26)**
- `libs/dibaso_workflows` — contracts (enums, DSL, API DTOs), compiler, runtime, scheduler, notifications, 5 executors
- Migration `0004_business_workflow_schema.py` — drops legacy tables, creates 5 `biz_*` tables
- `core_api/workflow_api.py` — 10 endpoints (CRUD definitions, run lifecycle, task actions)
- `job_worker/workflow_jobs.py` — 3 async loops
- `mcp_server` — 6 workflow tools
- `ui_shell` — `/workflows` list page, `/workflow-runs/[id]` detail page
- `examples/workflows/` — product_development_new_item.yaml, customer_dedupe_then_extension_pivot.yaml
- `docs/architecture/business_workflows.md` — full architecture document

**Prerequisites satisfied**
- Collaboration foundation (Phase 1) — notifications, threads, annotations
- Event envelope integration via `dibaso_common.eventing`

**Change log**
- **2026-03-26:** Created and fully implemented via `_devel/dibaso_business_workflow_execution.yaml` plan.
- **2026-04-27:** AI-enabled workflow slice landed — see Phase 1.6.

---

### Phase 1.6 — AI-Enabled Workflows (on-prem vLLM)
**Status:** 🟡 In progress (vertical slice landed)
**Current maturity:** `ai_step` task kind shipped; broader AI primitives planned

**Why this phase exists**
The Phase 1.5 module shipped a deterministic DAG engine but `AgentToolExecutor` was a placeholder and there were no typed AI task kinds, no structured-output enforcement, no on-prem model wiring. This phase upgrades the workflow module into an AI-enabled, on-prem-capable orchestrator while preserving the non-negotiables (deterministic state machine, all notifications via collab, RLS, AppError-only).

**Delivered (2026-04-27)**
- New task kind `ai_step` in `libs/dibaso_workflows/contracts/dsl.py`
- `AITaskBudget` (max_tokens, deadline_ms, max_repair_attempts, temperature, seed) and `OutputSchemaRef` on `TaskNode`
- `libs/dibaso_workflows/executors/ai_step.py` — calls `dibaso_ai_runtime.AIRuntimeService.chat()` (no raw httpx), structured-output parse + bounded repair loop, JSON-Schema validation
- New `vllm_remote` provider in `infra/ai/model-registry.yaml` (on-prem vLLM endpoint)
- New error codes `WF_AI_OUTPUT_INVALID`, `WF_AI_PROVIDER_FAILED`, `WF_AI_BUDGET_EXCEEDED`, `WF_AI_MISSING_PROMPT` in both `en.json` and `de.json`
- Example: `examples/workflows/ai_extract_company_facts.yaml` (single-node structured extraction)
- Tests: `tests/unit/test_ai_step_executor.py` (4 tests, mock-backed) and `tests/integration/test_ai_step_executor_onprem.py` (2 tests, gated by `DIBASO_AI_LIVE=1`)
- Live verification against on-prem vLLM serving `cyankiwi/Mistral-Small-4-119B-2603-AWQ-4bit` — both unstructured smoke and structured JSON-Schema extraction pass

**Delivered since**
- Bounded tool-calling loop in `libs/dibaso_workflows/executors/agent_tool.py` with a tool registry; example `examples/workflows/agentic_research.yaml`

**Remaining (planned, not yet started)**
- Additional typed AI primitives: `ai_extract`, `ai_classify`, `ai_summarize`, `ai_judge`
- RAG node `ai_retrieve` over `pgvector`
- Prompt registry (Jinja2 templates content-addressed; hash folded into `definition_hash`)
- Multi-model routing policy (small-first → escalate)
- Per-run token / cost / latency rollup into `biz_workflow_run.output_json.ai_summary`
- Eval harness (`tests/ai_evals/`) with golden sets and CI gating
- On-prem deployment recipe (compose profile + GPU sizing matrix)
- HITL auto-escalation when repair-loop exhausts confidence threshold

**Change log**
- **2026-04-27:** Vertical slice landed (`ai_step` + on-prem vLLM verified live).

---

### Phase 2 — External Service Boundaries and Enterprise-Core Integration  
**Status:** 🟡 In progress  
**Current maturity:** substantial implementation complete

Scope:
- public framework contracts/clients/mocks/gateways for external services
- service-availability abstraction and degradation patterns
- Enterprise Core boundary: typed client, circuit breaker, trace propagation
- UI degradation banner and service registry

**Current state (as of 2026-03-25)**
- `libs/dibaso_enterprise_core_contracts` — Pydantic DTOs for search, ingest, evidence, capabilities, errors
- `libs/dibaso_enterprise_core_client` — typed httpx client with circuit breaker, retry, trace propagation
- `apps/mocks/enterprise_core_mock` — FastAPI mock on port 8055 with seed data and error simulation
- `enterprise_core_gateway` refactored from stub to facade delegating to client
- `service_availability` module in `dibaso_common`: ServiceRegistry, ProbeCache, `@require_service` decorator
- `core_api`, `agent_api`, `mcp_server` wired with EC client + ServiceRegistry
- UI shell: service availability store + degradation banner
- Compose configs updated with `with-mocks` profile
- CI pipeline: contract compliance tests, boundary tests, compose validation
- 29 tests passing (11 contract + 18 integration)

**Remaining gaps**
- additional external service boundaries beyond Enterprise Core
- hardening of degradation patterns under edge conditions

**Change log**
- **2026-03-25:** Created during ARCH-001/002 execution. All 15 tasks across 9 batches complete.
- **2026-03-25:** Renumbered as Phase 2 during roadmap baseline reset.

---

### Business content — Party and address identity
**Status:** 🟢 First slice delivered
**Plan:** [_devel/archive/192_address_identity.yaml](_devel/archive/192_address_identity.yaml)

The first business domain built for real use instead of as a demo: one party and one location per real-world person, company and address.

**Delivered (as of 2026-12-09)**
- phonetic tier for given names in duplicate scoring (`libs/dibaso_party/src/dibaso_party/scoring.py`)
- `libs/dibaso_address` — country-pluggable reference-address resolver: source interface (sample / open / licensed), import job, resolver, `address_ref` on `mdm.location`
- providers for Switzerland, Austria, France and Czechia on sample data with switchable open sources; Germany on a synthetic mock of a licensed source
- backfill of existing locations, with steward merge reviews as a business workflow
- optional AI street-alias proposals, each approved by a steward

**Remaining**
- move the domain out of `dibaso_examples` into a named domain package (item B1 of plan 195 in [_devel/196_parked_backlog.yaml](_devel/196_parked_backlog.yaml))
- Germany against the licensed file, once it is bought (plan 196)

**Change log**
- **2026-12-09:** Added to the roadmap (plan 195); the work started 2026-12-03.

---

### Business content — E-Rechnung in & out
**Status:** 🟡 In progress (second flagship, decided 2026-12-09; the receipt of an XRechnung UBL invoice runs in the backend)
**Plan:** [_devel/198_e_rechnung.yaml](_devel/198_e_rechnung.yaml)

Receive, validate, archive and issue EN 16931 e-invoices (XRechnung, ZUGFeRD), with a DATEV export and bank statement matching, on top of the party data. The KoSIT validator is the gate; the format's legal changes up to 2035 exercise the upgrade gate of the loop.

---

### Phase 5 — Master Data Entity Resolution  
**Status:** ⚪ Planned

Scope:
- golden-record clustering and merge workflows
- `same_as` linkage resolution across semantic nodes
- confidence-scored entity matching
- human-in-the-loop review for ambiguous matches
- integration with Semantic Engine ABox and provenance

**Prerequisites**
- Phase 3 Semantic Foundation must be complete (ABox, same_as placeholders, provenance); Phase 3 is not scheduled, so entity resolution grows as business content above

**Current state (as of 2026-03-25)**
- `semantic.same_as` table is planned in Phase 3 as a placeholder
- no golden-record clustering exists yet; deterministic duplicate scoring and address identity are built outside the Semantic Engine, see "Business content" above (checked 2026-12-09)

**Change log**
- **2026-03-20:** Originally added as Phase 4.5.
- **2026-03-25:** Renumbered as Phase 5 during roadmap baseline reset.

---

## Not scheduled

Phases 3, 4, 6 and 7 are not scheduled (plan 195, 2026-12-09, carried by plan 213): no new platform subsystem starts unless a stage of plan 213, plan 211 or plan 212 needs it (plan 213, rule R8). Their scope stays here as a record.

### Phase 3 — Semantic Foundation  
**Status:** ⚪ Not scheduled  
**Planning artifact:** `_devel/archive/090_semantic_core_foundation_roadmap.yaml`

Scope:
- TBox/ontology registry backed by PostgreSQL, authorable in LinkML YAML
- relational ABox assertion layer (nodes, edges, same_as, provenance)
- semantic validation pipeline for ontology packages and assertion payloads
- first semantic query API (ID/alias resolution, node retrieval, graph-shaped neighborhoods)
- enterprise_core_gateway semantic module (registry, query, resolve, resources)
- job_worker jobs for ontology compilation and assertion projection
- MCP tool exposure for semantic query and registry inspection
- 4 public ontology packages (party, location, bank-account, resource)

**Architectural decisions**
- LinkML YAML as primary ontology authoring format
- PostgreSQL-first ABox storage (no mandatory graph DB)
- graph projection backend kept pluggable
- semantic writes are projection hooks around deterministic writes, not a new write path
- ontology packages are data-only artifacts loaded by the Semantic Engine at activation time
- 3 new libraries: `dibaso_ontology_engine`, `dibaso_semantic_store`, `dibaso_semantic_query`

**Later semantic expansion** (not in initial scope):
- selective materialization of semantic neighborhoods
- CQRS write-back hooks from semantic projections to deterministic stores
- advanced semantic query patterns (path queries, subgraph extraction)

**Prerequisites**
- Extension lifecycle (Phase 0) should be mature enough to register ontology packages
- Collaboration visibility model (Phase 1) should be stable

**Current state (as of 2026-03-25)**
- `enterprise_core_gateway` is a gateway/facade, not a RAG engine
- job_worker runs workflow, collaboration and reference-address loops; none of them is semantic (checked 2026-12-09)
- no semantic code, no `ontologies/` directory, no `docs/semantic/`, no `semantic.*` DB schema
- semantic core is **deferred** (`implementation_status: planned_only`) — no code exists in the repo

**Non-goals for this phase**
- no mandatory native graph database
- no full OWL reasoning or full SHACL runtime
- no entity-resolution/golden-record clustering (deferred to Phase 5)
- no replacement of the retrieval/evidence pipeline

**Change log**
- **2026-03-20:** Originally added as Phase 3.5.
- **2026-03-25:** Renumbered as Phase 3 during roadmap baseline reset.

---

### Phase 4 — Wasm Skills Runtime  
**Status:** ⚪ Not scheduled

Scope:
- skill registry
- packaging/signing/hashing
- scanning pipeline
- capability-based host functions
- safe runtime execution

**Current state (as of 2026-03-25)**
- placeholder/stub docs exist
- no production implementation yet

**Change log**
- **2026-03-25:** Renumbered from historical Phase 4 during roadmap baseline reset.

---

### Phase 6 — Advanced Agent Platform  
**Status:** ⚪ Not scheduled

Scope:
- heartbeat automation
- lane queues as a mature runtime subsystem
- stronger HITL patterns
- evidence bundle standardization
- richer deterministic automation flows
- model/prompt registry enforcement

**Current state (as of 2026-03-25)**
- pieces of the concept exist in docs/examples
- some supporting primitives exist
- full runtime maturity is not yet there

**Change log**
- **2026-03-25:** Renumbered from historical Phase 5 during roadmap baseline reset.

---

### Phase 7 — Vertical Domain Packs and Edge Execution  
**Status:** ⚪ Not scheduled

Scope:
- public and private business-domain packs on top of the framework
- example bundles demonstrating realistic packaged capabilities
- edge orchestration: robotics, warehouse/production integration
- external warehouse/task dispatch
- telemetry and edge-safe command routing

**Current state (as of 2026-03-25)**
- customer master-data examples and bundles exist as prototypes
- `edge_gateway` exists as a placeholder integration surface
- no fully realized vertical pack or production-grade edge runtime yet

**Change log**
- **2026-03-25:** Combined historical Phase 6 (Vertical domain packs) and Phase 7 (Robotics/edge) during roadmap baseline reset.

---

## Reading order for contributors

1. `README.md`
2. `ROADMAP.md`
3. relevant component `README.md`
4. relevant `AGENT_CHECKLIST.md`
5. `README_INDEX.md` (auto-generated index of all READMEs)

If you are changing:
- extensions or bundles → also read `docs/architecture/core_composition_framework.md`
- observability/AI runtime → also read `docs/architecture/observability_ai_runtime.md`
- UI shell → also read `docs/architecture/ui_shell_spec.md` and `docs/architecture/ui_flow_spec.md`
- external service boundaries → also read `docs/architecture/external_services.md` and `docs/architecture/enterprise_core_integration.md`
- semantic engine → also read `_devel/archive/090_semantic_core_foundation_roadmap.yaml` and `docs/semantic/` (once created)

---
