# dibaso-core — Technical Architecture

> **Audience:** Contributors, integrators, AI agents | **Last reviewed:** 2026-12-09

For what dibaso is, quickstart, and how to contribute, see [`README.md`](README.md).
For phase status and execution tracking, see [`ROADMAP.md`](ROADMAP.md).

This document describes **what is built, how the subsystems fit together, and the architectural principles they follow**.

## North Star

The north star, its measure and the current status are defined in [README.md](README.md#north-star). This section describes the technical path of one of its conditions: a plain-language change request becomes a live extension.

Agent output is treated as untrusted input until deterministic platform services prove otherwise. The target path is:

1. An agent writes a draft extension capsule: manifest, migrations, UI diffs, MCP diffs, i18n catalogs, tests, security posture, and evidence.
2. The platform validates the capsule with schemas, ownership ledgers, checksum verification, parser-backed SQL analysis, RLS/schema-isolation rules, and policy-as-code admission.
3. The platform runs the extension in a hermetic preview environment with synthetic or seeded data.
4. The extension-owned e2e scenarios run in required mode for the selected extension set, and platform-owned conformance suites also run: install, upgrade, uninstall, tenant isolation, i18n, UI DOM/screenshot checks, API errors, MCP/query/workflow smoke tests.
5. Production accepts only immutable, digest-addressed, signed artifacts with SBOM/provenance, an admission ALLOW verdict, preview evidence, and approval where policy requires it.
6. Runtime activation is tenant-scoped and snapshot-scoped, with staged rollout, quarantine, and rollback semantics.

This is the core architectural line: LLMs may generate; deterministic services decide what becomes active. Not every step is in the live activation path yet: [docs/development/extension-authoring.md](docs/development/extension-authoring.md) describes the pipeline and states the status of each step.

## Operational Run And Test Checklist

Use this command path when validating that the application is runnable and testable on a developer machine:

Host prerequisites (mandatory):
- `docker` + `docker compose`
- `python3` + `uv`
- `rustc` + `cargo`
- `node` + `npm` + `corepack`

Container note:
- We install dependencies in service Docker images for containerized flows.
- Host prerequisites are still required for host-executed developer commands (`make`, `uv`, `cargo`, `pnpm` via `corepack`).

```bash
# mandatory dependency preflight
make doctor

# local runtime stack
./scripts/dev_fast_up.sh

# backend tests
uv run python -m pytest tests/unit -q
uv run python -m pytest tests/integration -q

# rust hot-path tests
cargo test -p dibaso_rust_core

# frontend tests
corepack enable
corepack pnpm -r test
```

Validation signals:
- `make doctor` must return exit code `0`.
- `docker compose` services must come up healthy.
- Unit/integration/Rust/frontend test commands should complete without failures.

---

## Architecture principles

- **Deterministic truth stays deterministic.** Typed services + PostgreSQL own business state. LLMs never write directly.
- **Probabilistic planning stays contained.** LLMs operate behind strict tool schemas, policy gates, and evidence trails.
- **AI-authored extensions are untrusted until admitted.** Generated manifests, SQL, UI diffs, MCP diffs, and tests must pass deterministic validation, preview execution, provenance checks, and policy gates before activation.
- **Chat-first is the primary UX** — without banning rich pages where required.
- **Humans and AI agents are first-class operators.** Both use the same APIs.
- **On-prem is non-negotiable:** Keycloak, PostgreSQL, Garage (S3), OpenSearch, vLLM — self-hostable.
- **Performance headroom** comes from a Python 3.14 control plane and Rust hot paths (PyO3).
- **Testing is hermetic and process-oriented**, not "shared-test-system and pray".
- **Extensions are schema-driven**, not fork-and-patch.

---

## Architectural layers

The framework is organized around five major concerns:

### Deterministic core
The part that owns truth and writes. Domain-safe API actions, policy-aware writes, metadata/data APIs for UI, approval hooks, extension lifecycle governance, persistence and audit integration. Centered on `core_api` plus shared libraries.

### Agent-facing layer
Prompts and agent flows that assist but **do not replace** deterministic APIs. Classifies prompt category, routes to the correct workflow surface, calls deterministic tools, requests approvals, and attaches evidence and correlation metadata. Represented by `agent_api`, `mcp_server`, and shared AI runtime libraries.

### Dynamic UI layer
A metadata-driven rendering engine, not hand-built forms. The backend provides entity schema, list/card view schema, user preferences, and role profiles. The frontend composes those into the running UI.

### Extension and composition layer
The framework treats change as a first-class lifecycle: extension packages, bundle manifests, metadata diffs, UI diffs, MCP/tool diffs, migrations, generated tests, and composition planning. The Core Composition Framework (`dibaso_composition`) discovers, validates, orders, and activates extensions.

For AI-authored extensions, this layer is also the production safety boundary. Agents may create draft capsules, but admission must be deterministic: manifest schema validation, package dependency resolution, namespace ownership, SQL migration classification, RLS/schema isolation, MCP capability limits, extension-owned required-mode e2e scenarios, platform conformance tests, provenance/signature verification, and snapshot-scoped activation.

### Query catalog layer
The snapshot-aware **query catalog** describes read queries as compiled contracts. The `dibaso_query_introspection` library scans SQLAlchemy metadata and extension manifests to produce a column/relationship catalog. The `dibaso_query_catalog` library compiles YAML query specs into `QueryContract` objects with SHA-256 hashes, join-safety validation, and deterministic approval rules, and stores them in `platform.query_catalog`. The catalog is compiled and stored but not yet used at runtime: services still run their own SQL.

### Observability and AI runtime
Request correlation (`x-request-id`, trace propagation), metrics, JSON logging, audit trace binding, and AI runtime policies (retries, deadlines, circuit breaking, concurrency guards, fallback strategies). Central to the framework's credibility as a safe agent-ready runtime.

### Normalization and duplicate detection
Contact normalization uses a hybrid phonetic architecture:

- **Cologne Phonetic (Kölner Phonetik)** — computed in application code (Rust `cologne_phonetic()` / Python fallback). Stored as `surname_cologne TEXT` with a btree index. *Not* computed by PostgreSQL — `soundex()` is Russell Soundex (English, 1918), not Cologne.
- **Daitch-Mokotoff Soundex** — computed by a PostgreSQL trigger on `INSERT`/`UPDATE` of `surname_norm`. Requires PostgreSQL 17+ (`daitch_mokotoff()` was added in PG 17). Stored as `surname_dm TEXT[]` with a GIN index.
- **Double Metaphone** — computed by the same PostgreSQL trigger via `dmetaphone()` / `dmetaphone_alt()` from the `fuzzystrmatch` extension.
- **GeoNames Place Alias Resolver** — resolves place exonyms (Genf↔Genève, Hermannstadt↔Sibiu) via the `PlaceAliasResolver` trait backed by the `semantic_place_alias` table (GeoNames alternateNamesV2 data).
- **Five-tier match scoring** — (1) exact normalized match, (2) phonetic shortlist (Cologne/DM), (3) fuzzy similarity (pg_trgm), (4) contextual enrichment (address, org, identifiers), (5) threshold routing.
- **Extension-scoped thresholds** — each extension bundle can define `match_config` in its manifest with `auto_merge_threshold`, `review_threshold`, and `min_similarity` for both name and address dimensions.
- **HITL routing** — ambiguous matches (score between review and auto-merge thresholds) are routed to a `human_form` task in the business workflow module for human review via the approve/reject flow.
- **libpostal (deferred)** — L2 address text normalization via libpostal is deferred. Evaluation of the `rust-postal` crate determined incompatibility with the current Rust toolchain. Street normalization uses the `aliases.toml` fallback. See `_devel/008_1_normalization_remediation.yaml` for details.

---

## Technology stack

| Layer | Technology | Role |
|-------|-----------|------|
| Backend services | Python 3.14, FastAPI, Starlette | Deterministic APIs, MCP server |
| Hot paths | Rust, PyO3 | Performance-critical computation |
| Frontend | SvelteKit 5 (runes), AG Grid | Dynamic metadata-driven UI shell |
| Database | PostgreSQL 17, Alembic | Business truth, multi-tenant RLS |
| Identity | Keycloak | Authentication, coarse authorization |
| Object storage (planned) | Garage (S3-compatible) | Document / attachment storage; no service uses it yet, compose profile `storage` |
| Observability | OpenTelemetry, Prometheus, Grafana | Traces, metrics, dashboards |
| AI runtime | OpenAI-compatible providers, vLLM | LLM provider abstraction |
| Packaging | Docker (one image per service), `uv`, `pnpm` | Build and deployment |

---

## Subsystem map

### Deployable services (`apps/`)

| Service | Purpose | Current state |
|---------|---------|---------------|
| `core_api` | Deterministic CRUD, metadata, composition activation, Alembic migrations | Operational |
| `agent_api` | Prompt-driven extension redesign previews, master-data chat with HITL review, AI-runtime demo endpoints (orchestration of durable flows lives in `libs/dibaso_workflows`) | Operational |
| `mcp_server` | MCPServer (MCP SDK 2) tool server exposing deterministic tools to AI agents | Operational — 12 tools shipped (master data, workflow/HITL, demo) |
| `enterprise_core_gateway` | Gateway to ORPRA.AI Enterprise Core RAG module | Facade delegating to EnterpriseCoreClient |
| `job_worker` | Background jobs: workflow scheduling, task execution, timeout sweeper, ontology compile (Phase 3) | Operational — 3 workflow loops |
| `edge_gateway` | Edge/robot dispatch gateway, telemetry (Phase 7) | Design and stubs |
| `ui_shell` | SvelteKit 5 dynamic app shell (lists, cards, omnibar, chat) | Operational |

### Shared libraries (`libs/`)

| Library | Purpose |
|---------|---------|
| `dibaso_common` | Security context, DB helpers (RLS, pools), event envelope (`eventing/`), observability primitives, JSON/serialization |
| `dibaso_ai_runtime` | Provider abstraction, retry/deadline/circuit/fallback, streaming, offline mock |
| `dibaso_ui_runtime` | Framework-level generic entity UI runtime: registry, FastAPI router, sparse preferences, default card view, math-CAPTCHA, identifier alias. See [_devel/archive/010_execution_plan.yaml](_devel/archive/010_execution_plan.yaml) |
| `dibaso_composition` | Core Composition Framework: manifest discovery, conflict detection, ordering, activation planning |
| `dibaso_examples` | Example domain plugins (e.g. customer) that REGISTER against `dibaso_ui_runtime`. Reserved for examples — never the home of framework-level runtime code. |
| `dibaso_rust_bindings` | PyO3 bindings to Rust hot-path crates |
| `dibaso_testkit` | Disposable Postgres environments, RLS-aware fixtures, API/DB assertion helpers |
| `dibaso_query_contracts` | Shared Pydantic models, enums, and query spec types for the query catalog |
| `dibaso_query_introspection` | SQLAlchemy/extension metadata scanning, column/relationship catalog compilation |
| `dibaso_query_catalog` | Query compiler, catalog writer, and validation |
| `dibaso_workflows` | Business workflow engine: YAML DSL, DAG compiler, runtime, scheduler, executors, notifications |

**Not scheduled (Phase 3, plan 195) — `implementation_status: planned_only`:**

| Library | Purpose |
|---------|---------|
| `dibaso_ontology_engine` | TBox/ontology authoring, LinkML compilation, registry, validation, semantic DTOs |
| `dibaso_semantic_store` | ABox persistence (nodes, edges, assertions, provenance), domain-to-semantic mappings |
| `dibaso_semantic_query` | Semantic query planning, response framing, graph projection abstraction |

### Frontend packages (`packages/`)

| Package | Purpose |
|---------|---------|
| `dibaso-grid` | AG Grid wrapper for metadata-driven list views |
| `dibaso-ui-renderer` | Card/detail view renderer consuming UI metadata |
| `dibaso-ui-contracts` | Shared TypeScript types for UI metadata DTOs |
| `dibaso-chat` | Chat panel and message rendering |
| `dibaso-formatting` | Locale-aware formatting utilities |

### Infrastructure (`infra/`)

PostgreSQL (with RLS), Keycloak, Garage (S3, planned, compose profile `storage`), OpenTelemetry Collector, Prometheus, Grafana, Caddy (reverse proxy / TLS).

---

## What is open source vs what is integrated externally

`dibaso-core` is the **open framework**. It owns: deterministic platform patterns, extension lifecycle, metadata/UI generation, MCP integration surfaces, observability/runtime foundations, and test harnesses.

Some highly specialized services (advanced retrieval, semantic graph runtime, entity resolution) are designed as **optional external services**, integrated through:
- typed contract packages
- resilient clients with auth, retry, deadline, and circuit-breaker policies
- mock services for local development and CI
- capability discovery and graceful degradation

The open framework is complete and usable on its own. External services add domain-specific capabilities — they are not missing pieces. When an external service is unavailable, the framework degrades visibly and safely rather than crashing.

---

## What is delivered today

### Headless AI-native business engine
- **FastAPI services** with consistent error envelopes, request correlation IDs, OpenTelemetry hooks, strict `SecurityContext` decoding, and service-owned Alembic migrations.
- **Agent & orchestration scaffolding:** prompt-driven redesign previews, HITL-aware action routes, composition planning, audit/evidence direction.
- **MCP server foundation** for exposing deterministic tools to AI agents.
- **Flagship workflow:** Customer Master Data Stewardship — exercises the full framework end-to-end across UI, deterministic API, MCP tools, AI-assisted chat, and HITL approval. See `docs/examples/customer_master_data_stewardship.md`.

### Dynamic extension and composition model
- Extension packages with metadata patches, UI diffs, MCP diffs, Alembic migrations, generated tests, and delivery plans.
- Bundle manifests and the Core Composition Framework (CCF) — discovers packages, detects conflicts, computes ordering, builds activation plans, persists snapshots.

### Dynamic UI shell
- SvelteKit-based app shell with metadata-driven list/card routes, omnibar resolution, role profiles, user preferences.
- AG Grid wrapper and card renderer packages.

### Observability and AI-runtime resilience
- Request/trace correlation from SSR through every backend. Span-level redaction. HITL metrics. 5 Prometheus alerts. Grafana dashboards.
- AI-runtime: provider abstraction, retry/deadline/circuit-breaker, fallback chain logging, streaming cancellation, config validation, offline mock (7 modes).

### Public extension examples
- `customer-notes`, `customer-linkedin-profile`, `party-bank-accounts` extensions.
- `customer-master-data-pack` bundle.

### Developer safety rails
- On-prem local stack (`docker compose`), release packaging/verification scripts, human + agent checklists, isolated DB testing patterns.

---

## Security model

- **Keycloak** handles authentication and coarse identity administration.
- **`SecurityContext`** is extracted from JWT on every request — carries tenant, roles, permissions.
- **Row-Level Security (RLS)** is enforced at the PostgreSQL level, scoped by `tenant_id`.
- **Domain authorization** is enforced in service code after `SecurityContext` extraction.
- **Prompt injection resistance** is addressed via deterministic authorization after prompt classification, not by trusting prompt text.
- **Audit** — all protected actions log `request_id`, `trace_id`, capability, target resource, policy outcome.

See `SECURITY.md` and `_devel/dibaso_security_prompt_guardrails_implementation.yaml` for the full security plan.

---

## Extension model

Extensions are the primary mechanism for adding business capabilities:

1. **Extension package** — a folder containing metadata patches, UI diffs, MCP diffs, SQL migrations, tests, and a manifest.
2. **Bundle** — a group of extensions activated together as a coherent feature.
3. **Ontology package** (Phase 3) — a data-only artifact containing LinkML YAML, JSON-LD contexts, and mapping declarations, loaded by the Semantic Engine.
4. **Preview** — the platform activates a candidate capsule in an isolated environment and runs required extension-owned scenarios plus platform-owned conformance suites.
5. **Admission** — deterministic policy evaluates the exact artifact digest, manifest, SQL analysis, ownership claims, tests, provenance, and evidence.
6. **Activation** — the CCF applies approved extensions/bundles to a target tenant/snapshot with staged rollout, quarantine, and rollback semantics.

Extensions never fork the framework. They compose on top of it.

AI agents do not get a shortcut around this lifecycle. A generated extension is only a draft until the platform has admitted the immutable artifact and produced preview evidence.

See `docs/architecture/core_composition_framework.md` and the `examples/` directory.

---

## Database schemas

| Schema | Owner | Purpose |
|--------|-------|---------|
| `core` | core_api | Business entities, metadata, composition state |
| `auth` | core_api | Session, role, permission primitives |
| `workflow` | core_api | Business workflow definitions, runs, tasks, attempts, events (5 `biz_*` tables) |
| `platform` | core_api | Platform configuration, feature flags |
| `audit` | core_api | Audit log entries |
| `ui` | core_api | UI metadata, view configurations, omnibar command log |
| `mdm` | core_api | Master data management tables |
| `semantic` | core_api (Phase 3) | Ontology registry, ABox nodes/edges/assertions, provenance |
| `security` | core_api (planned) | Prompt classification, authorization policies |

All tenant-scoped tables enforce RLS via `tenant_id`. Migrations are managed by Alembic under `apps/core_api/alembic/`.

---

## AI runtime configuration

The AI runtime uses a 3-layer precedence model:

1. **Environment variables** (`DIBASO_AI_BASE_URL`, `DIBASO_AI_MODEL_ALIAS`, etc.) — highest priority
2. **`settings.toml`** `[ai]` section — local overrides
3. **`infra/ai/model-registry.yaml`** — model catalog with aliases and provider URLs
4. **Hardcoded defaults** in `config.py` — lowest priority

See `infra/ai/` for model registry configuration and `settings.toml` for local runtime settings.

---

## Local development modes

### `dev_fast`
- `http://localhost` — minimal friction for day-to-day coding
- `./scripts/dev_fast_up.sh`

### `dev_secure`
- Local HTTPS with development certificates and Caddy reverse proxy
- Used for auth, service worker, PWA, push, and realistic browser-security testing
- `./scripts/dev_secure_up.sh`

See `compose/README.md` for the full list of profiles and configuration options.

---

## Build and packaging discipline

- **Python workspace lockfile:** `uv.lock` managed by `uv`
- **Frontend workspace lockfile:** `pnpm-lock.yaml`
- **Docker images:** one per service, multi-stage builds via `docker-bake.hcl`
- **Release packaging:** `scripts/package_release.py` excludes generated artifacts; `scripts/verify_artifact.py` validates before distribution
- **Lockfile checks:** `scripts/check_lockfiles.py` enforces lockfile freshness in CI
- **CI/CD:** GitHub Actions workflows in `.github/workflows/` — see [`docs/architecture/github_devops_policy.md`](docs/architecture/github_devops_policy.md) for policy and [`docs/development/GITHUB_ACTIONS_DEVOPS_HOWTO.md`](docs/development/GITHUB_ACTIONS_DEVOPS_HOWTO.md) for manual setup
- **Release automation:** tag-triggered release workflow with artifact attestations — see `.github/workflows/release.yml`

> **Post-setup note**: After creating the `release` environment in GitHub Settings, uncomment `environment: release` in `.github/workflows/release.yml`.

See `scripts/README.md` and `docker/python/BUILD_MATRIX.md`.

---

## Collaboration Foundation (Phase 1 — complete)

The Collaboration Foundation adds structured collaboration primitives on top of the deterministic core:

- **Library-first:** business logic lives in `libs/dibaso_collaboration`, consumed by `core_api` and `job_worker`.
- **Data model:** 10 tables in the `collab` and `platform` schemas — groups, resource links, threads, comments, annotations, notification events, inbox, and delivery attempts.
- **API surface:** `core_api` hosts `/v1/collab/*` routes (threads, comments, annotations, inbox, SSE stream).
- **Async delivery:** `job_worker` handles fan-out, push delivery, and cleanup via `collaboration_jobs.py`.
- **UI components:** `NotificationCenter`, `ThreadPanel`, and `AnnotationSidebar` in `ui_shell`.
- **Authorization:** 6 visibility scopes, internal/external principal boundary, RLS on all collaboration tables.
- **Realtime:** SSE for live updates; Web Push for background delivery. No WebSockets in this phase.
- **Event envelope:** collaboration events use the shared `EventEnvelope` from `dibaso_common.eventing`.

See `_devel/006_collaboration_foundation_implementation.yaml` for the full plan.

---

## Semantic Engine (Phase 3 — not scheduled)

The Semantic Engine adds a TBox/ABox semantic layer on top of the deterministic core:

- **TBox (ontology registry):** LinkML YAML ontologies compiled into JSON Schema, Python models, and JSON-LD contexts. Stored in `semantic.*` tables.
- **ABox (assertion layer):** Nodes, edges, assertions with provenance and visibility. Projected from deterministic domain rows by job worker tasks.
- **Query API:** ID/alias resolution, neighborhood traversal, graph-shaped JSON-LD responses. Served by `enterprise_core_gateway`.
- **MCP tools:** `semantic_query`, `semantic_resolve`, `semantic_registry_inspect` — agent-accessible semantic discovery.
- **No mandatory graph DB.** PostgreSQL-first with a pluggable projection backend.

See `_devel/007_semantic_core_foundation_roadmap.yaml` for the full execution plan.

---

## What not to assume

Do **not** assume that:
- every `apps/` folder is fully mature just because it exists — check the "Current state" column in the subsystem map
- every roadmap phase is complete just because the concept is documented
- all deep proprietary service logic is meant to live in this repo — see the boundary section above
- prompt handling is a substitute for deterministic authorization or audit

The repo includes production-critical core, public flagship examples, integration boundaries, and future scaffolds. Understanding which category a component falls into is essential before modifying it.

---

## Start here

### If you are a human contributor
1. [`README.md`](README.md) — the pitch and quickstart
2. [`ROADMAP.md`](ROADMAP.md) — phase status
3. [`README_INDEX.md`](README_INDEX.md) — full inventory of every README
4. The README and `AGENT_CHECKLIST.md` for the component you want to touch

### If you are an AI coding agent
1. `docs/agents/README.md` — how the repo guides AI contributors
2. [`README_INDEX.md`](README_INDEX.md) and [`AGENT_CHECKLIST_INDEX.md`](AGENT_CHECKLIST_INDEX.md) — locate relevant docs
3. The target component's `AGENT_CHECKLIST.md`
4. `docs/architecture/core_composition_framework.md` — if changing extension or bundle behavior

### If you want examples
- `docs/examples/README.md` — example workflows and extension packages
- `examples/` — extension manifests, metadata patches, UI diffs, migrations
