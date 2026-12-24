# dibaso-core (Apache 2.0)

> **Audience:** Contributors, integrators, AI agents | **Last reviewed:** 2026-12-09

dibaso-core: An on-prem-first, agent-readable framework for business systems that can change themselves safely under rules.

Most business software is expensive because changing it is dangerous. dibaso-core is built so that the system writes its own changes under your rules: AI proposes the change; deterministic rules decide what deploys.

## North Star

The clerk work of a company runs with no clerk. AI agents and robots do the steps, and deterministic gates decide. A person decides only the cases that the data does not prove. To do this, the framework must be easy to adapt and to change. Data security is very important. It is a must that no change or upgrade breaks production.

Anyone may ask for a change in plain language. An AI agent builds it as an extension with its tests. Deterministic gates (validation, policy-as-code admission, a hermetic preview, signed artifacts, staged activation) decide whether it goes live. In short: agents generate; dibaso verifies, tests, signs, scopes, and activates under policy.

**How we know we are there.** Each part of the north star has a measure.

- **Work with no clerk:** for each business process, the share of the cases that complete with no human task and with no manual act. A case that waits for a person, and a case that fails, are in the divisor.
- **Gates decide:** the number of cases where a gate decided and the result was wrong. The target is 0. No data gives this number today, so its first form is a list of the known cases. Each case gets a test.
- **A person for the rest:** for each case with a human task, the wait time of the task and the reason that sent the case to a person.
- **Easy to change:** one scenario, kept green: a plain-language request becomes a live extension in one tenant, passing every gate with no manual wiring, and a deliberately harmful request is denied. The time from request to live is reported.
- **Data security:** each module that calls a model writes a clearance record, and the UI has a login with no token in JavaScript.
- **Production:** one test, kept green: an upgrade that breaks a customer change is blocked, and an upgrade that keeps it passes.

**Where we are (2026-12-24).** No measure for a business process runs yet.

- Work with no clerk: one clerk process runs in the backend, the receipt of an inbound e-invoice (XRechnung). No code counts the cases that complete with no person. The UI has no list of the workflow tasks that wait for a person.
- Data security: the AI data clearance writes one record for each execution of a workflow `ai_step`. Two other modules call a model and write none. The UI has no login.
- Production: no gate examines an upgrade.
- Easy to change, in the live activation path: policy-as-code admission (OPA/Rego), the approval workflow in which a human cannot override a deterministic DENY, segregation of duties, an append-only approval ledger, migrations, and snapshot publication.
- In the path but without its input: capsule verification (cosign, CycloneDX SBOM, SLSA-style provenance). Nothing builds or signs a capsule yet, so a production deployment denies every activation and a development stack activates only with an explicit dev flag.
- Built and tested as libraries, not yet wired into that path: the agent authoring boundary, the hermetic preview runner, the test gate at promotion, canary and quarantine controls, and the per-tenant snapshot service.
- Not built: an agent that authors an extension from a request. The `from-prompt` example endpoints return prepared previews of three example extensions and call no model.

Status per step: [docs/development/extension-authoring.md](docs/development/extension-authoring.md). The plan that gives the sequence of work, with the inbound e-invoice as the first process: [_devel/213_clerk_work_with_no_clerk.yaml](_devel/213_clerk_work_with_no_clerk.yaml).

<!-- TODO: Add a screenshot or GIF here showing the UI shell, omnibar, and HITL flow -->

## Try it

```bash
git clone https://github.com/dibaso-GmbH/dibaso-core.git
cd dibaso-core
cp .env.example .env
make doctor
./scripts/dev_fast_up.sh
```

Services start at: UI `localhost:4173` · Core API `localhost:8010` · Agent API `localhost:8020` · MCP `localhost:8030` · Keycloak `localhost:8080`

Open the UI shell, search for a customer record, and explore the extension-driven master data workflow.

## Run And Test Locally

Prerequisites (mandatory on host):
- `docker` + `docker compose`
- `python3` + `uv`
- `rustc` + `cargo`
- `node` + `npm` + `corepack`

Why host prerequisites if Docker exists:
- Service images can include build/runtime dependencies, but commands like `make doctor`, `uv run ...`, `cargo test`, and `corepack pnpm ...` are executed on the host shell unless you explicitly run them inside a container.
- This repository supports both host-driven and container-driven workflows, so host prerequisites are part of the operational contract.

```bash
# 1) Verify required local dependencies first (mandatory)
make doctor

# 2) Start local stack
./scripts/dev_fast_up.sh

# 3) Run backend unit tests
uv run python -m pytest tests/unit -q

# 4) Run integration tests (Docker required)
uv run python -m pytest tests/integration -q

# 5) Run Rust hot-path tests
cargo test -p dibaso_rust_core

# 6) Run frontend tests
corepack enable
corepack pnpm -r test
```

Expected outcomes:
- `make doctor` exits `0`.
- `dev_fast_up.sh` starts UI/Core/Agent/MCP/Keycloak services.
- Unit and integration tests pass.
- Rust tests pass.

## Purpose

dibaso-core is an open framework for building deterministic, agent-ready business applications. It provides metadata-driven UI, MCP-native tool surfaces, governed extension composition, and a fully self-hostable stack — so teams can ship business software that is safe to extend, safe for AI, and safe to run on-prem.

## Why this exists

Business software is still too often:
- page-first instead of intent-first,
- brittle under customization,
- unsafe when AI is bolted on later,
- hard to test because business state is shared and mutable,
- difficult to run on-prem without cloud lock-in.

## What makes it different

**Deterministic core, non-deterministic planning.**
AI can classify, route, suggest, and gather evidence — but all business writes go through deterministic APIs, policy checks, and human approval where required. LLMs never own the data.

**Extensions instead of customization traps.**
Changes go through a governed lifecycle: manifests, metadata patches, UI diffs, MCP diffs, migrations, generated tests, composition plans, and activation policies. The goal: let the software evolve without turning the next upgrade into a disaster.

**Metadata-driven UI.**
The frontend is a rendering engine, not a pile of hand-coded forms. Lists, cards, tabs, sections, visibility, and personalization are driven by schema and view metadata from the backend.

**MCP-native.**
Deterministic capabilities are exposed to AI clients through MCP tool surfaces, not ad hoc chat wrappers.

**On-prem first.**
The stack (Keycloak, PostgreSQL, Garage, vLLM, OpenTelemetry) is fully self-hostable. No cloud lock-in required.

## Use it to build

- internal business applications and back-office tools
- ERP-class process modules and approval workflows
- partner and customer portals
- safe agent workflows with evidence and HITL
- document-aware business applications
- master-data stewardship workflows

## Flagship workflow

**Customer Master Data Stewardship** — the strongest public demonstration of the framework:

- Search and open customer records through the dynamic UI shell
- Detect duplicates or near-duplicates
- Attach notes, LinkedIn metadata, and bank-account data through the extension model
- Use agent assistance to propose or validate changes
- Require human confirmation where ambiguity or risk exists
- Keep evidence, audit, and request traceability attached to the flow

This workflow exercises metadata-driven UI, deterministic APIs, MCP tools, AI-assisted chat, and HITL approval in one end-to-end slice.
See `docs/examples/customer_master_data_stewardship.md` for the full contract, and `examples/customer_master_data_stewardship/` for the runnable reference with seed data, evidence examples, and tests.

## Native workflow engine

The workflow engine is where the north star's rule runs: every gate, approval, review and AI step
is a node of a workflow definition, and every transition is recorded. It is the platform's own
deterministic, replay-safe engine in [libs/dibaso_workflows/](libs/dibaso_workflows/README.md) — no
external orchestrator required, just Postgres. Key properties:

- Append-only `biz_run_event` history with `wf:{run_id}:node:{node_key}:attempt:{n}:event:{type}` idempotency keys.
- AST-enforced *deterministic zone* (interpreter files may not import `random`/`httpx`/`asyncpg`, may not call `datetime.now()`/`uuid.uuid4()`, etc.).
- `WorkflowRunStatus` / `TaskStatus` are `StrEnum` with `StatusMeta` (outcome, terminality, color, i18n key). SQL binds status sets as parameters (`status = ANY($n::text[])`).
- Engine-neutral contracts in `contracts/engine.py` make the engine **Temporal-compatible by design** — workflow definitions do not change if you ever promote.
- `CURRENT_INTERPRETER_VERSION` + `patched()` mirror Temporal's `workflow.patched()` semantics for safe versioning.
- `native_time_skipping` pytest fixture runs timer/retry tests in microseconds.

See [docs/agents/skills/workflow_engine_pattern.md](docs/agents/skills/workflow_engine_pattern.md) for the agent-facing contribution rules.

## What is open source, and what is not

`dibaso-core` is the **open framework**. It includes:
- deterministic platform patterns and APIs
- extension composition and activation
- the dynamic UI shell
- MCP server infrastructure
- observability and AI runtime foundations
- typed contracts and resilient clients for external services
- mock services for local development and CI
- test harnesses, examples, and documentation

Some highly specialized services (advanced retrieval, semantic graph runtime, entity resolution) are designed to live as **optional external services**, integrated through contracts, clients, and mocks. The open framework is complete and usable on its own — external services add capabilities, they are not missing pieces.

## Key documents

| Document | Purpose |
|----------|---------|
| [`TECHNICAL_README.md`](TECHNICAL_README.md) | Architecture, subsystems, security model |
| [`ROADMAP.md`](ROADMAP.md) | Implementation phases and status |
| [`README_INDEX.md`](README_INDEX.md) | Auto-generated index of every README |
| [`AGENT_CHECKLIST_INDEX.md`](AGENT_CHECKLIST_INDEX.md) | Auto-generated index of every agent checklist |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | How to contribute |
| [`SECURITY.md`](SECURITY.md) | Responsible disclosure |
| [`docs/development/GITHUB_ACTIONS_DEVOPS_HOWTO.md`](docs/development/GITHUB_ACTIONS_DEVOPS_HOWTO.md) | Manual GitHub settings setup guide |
| [`docs/development/github_actions_manual_setup.md`](docs/development/github_actions_manual_setup.md) | Extended manual setup checklist (rulesets, environments, OIDC, attestations) |
| [`docs/development/e2e-quickstart.md`](docs/development/e2e-quickstart.md) | End-to-end scenario runner quickstart |
| [`docs/architecture/github_devops_policy.md`](docs/architecture/github_devops_policy.md) | CI/CD and repository governance policy |

## Repository layout

```text
apps/       deployable services (one Docker image per app)
libs/       shared Python packages (including query catalog, composition, AI runtime)
crates/     Rust crates / hot paths
packages/   frontend Svelte/SvelteKit packages
infra/      local and on-prem runtime dependencies/configs
compose/    local stack definitions
docs/       architecture, testing, agent guidance
examples/   extension packages, bundles, metadata/UI/MCP/migration artifacts
tests/      unit, integration, and load-test scaffolding
```

## Phase status

Use `ROADMAP.md` as the authoritative source of truth.

### Current summary (2026-12-09)

The current repository is the **baseline** — historical Phase 0 (Foundation) and Phase 1 (Headless core + MCP MVP) are complete and archived in `docs/history/`.

- **Phase 0 — Extension Lifecycle Completion (the loop):** 🟡 In progress
- **Phase 1 — Collaboration Foundation:** ✅ Complete
- **Phase 1.5 — Business Workflow Module:** ✅ Complete
- **Phase 1.6 — AI-Enabled Workflows:** 🟡 In progress
- **Phase 2 — External Service Boundaries and Enterprise-Core Integration:** 🟡 In progress
- **Business content — party and address identity:** 🟢 First slice delivered
- **Phase 3 — Semantic Foundation:** ⚪ Not scheduled (plan 195)
- **Phase 4 — Wasm Skills Runtime:** ⚪ Not scheduled (plan 195)
- **Phase 5 — Master Data Entity Resolution:** ⚪ Planned
- **Phase 6 — Advanced Agent Platform:** ⚪ Not scheduled (plan 195)
- **Phase 7 — Vertical Domain Packs and Edge Execution:** ⚪ Not scheduled (plan 195)

## Start here

### Humans
1. Read the technical architecture in [`TECHNICAL_README.md`](TECHNICAL_README.md)
2. See implementation phases in [`ROADMAP.md`](ROADMAP.md)
3. Browse [`README_INDEX.md`](README_INDEX.md) for a full inventory of every README
4. Read the README for the component you want to change
5. Read the matching `AGENT_CHECKLIST.md` even if you are a human contributor

### Agents
1. Read the technical architecture in [`TECHNICAL_README.md`](TECHNICAL_README.md)
2. Read `docs/agents/README.md`
3. Consult [`README_INDEX.md`](README_INDEX.md) and [`AGENT_CHECKLIST_INDEX.md`](AGENT_CHECKLIST_INDEX.md) to locate relevant docs
4. Read the target component `AGENT_CHECKLIST.md`
5. If changing extension or bundle behavior, also read:
   - `docs/architecture/core_composition_framework.md`
   - `docs/agents/extension_playbook.md`

## CI/CD and release discipline

All pull requests run through GitHub Actions CI:

- **Python CI** — lint (Ruff), unit tests, contract tests, integration tests, doc checks
- **Frontend CI** — typecheck, lint, test
- **Release build** — release zip, docker compose validation
- **Security** — CodeQL scanning (Python + JS/TS), dependency review

Advisory jobs (allowed to fail): Rust bindings, free-threaded Python smoke test.

All external actions are pinned to immutable SHAs. Dependabot keeps them current.

Required checks are documented in [`docs/development/GITHUB_ACTIONS_DEVOPS_HOWTO.md`](docs/development/GITHUB_ACTIONS_DEVOPS_HOWTO.md).  
CI/CD policy decisions are captured in [`docs/architecture/github_devops_policy.md`](docs/architecture/github_devops_policy.md).

Release workflow: tag a version (`vX.Y.Z`) → CI builds and verifies → artifact attestation → GitHub Release with assets.

> **Post-setup note**: After creating the `release` environment in GitHub Settings, uncomment `environment: release` in `.github/workflows/release.yml`.

The framework uses `uv` for the Python workspace and `pnpm` for the frontend workspace.

Relevant docs: `docs/development/lockfiles.md` · `docker/python/BUILD_MATRIX.md` · `docs/architecture/phase0_hardening.md`

Relevant scripts: `scripts/check_lockfiles.py` · `scripts/package_release.py` · `scripts/verify_artifact.py`

## Contributing

Contributions are welcome, especially around framework hardening, test automation, metadata/UI rendering, extension examples, MCP tools, observability, and documentation quality.

- [`CONTRIBUTING.md`](CONTRIBUTING.md) — process, expectations, and contribution model
- [`SECURITY.md`](SECURITY.md) — responsible disclosure
- [`README_INDEX.md`](README_INDEX.md) — auto-generated index of all READMEs
- [`AGENT_CHECKLIST_INDEX.md`](AGENT_CHECKLIST_INDEX.md) — auto-generated index of all agent checklists
- [`TECHNICAL_README.md`](TECHNICAL_README.md) — architecture, subsystems, security model, extension model

## Related docs

- [`TECHNICAL_README.md`](TECHNICAL_README.md) — architecture, subsystems, security model
- [`ROADMAP.md`](ROADMAP.md) — implementation phases and status
- [`CONTRIBUTING.md`](CONTRIBUTING.md) — how to contribute
- [`README_INDEX.md`](README_INDEX.md) — auto-generated index of all READMEs
- [`AGENT_CHECKLIST_INDEX.md`](AGENT_CHECKLIST_INDEX.md) — auto-generated index of all agent checklists
- [`SECURITY.md`](SECURITY.md) — responsible disclosure

## Licensing

- Code in this public repo is licensed under **Apache License 2.0**
- `NOTICE` and `TRADEMARKS.MD` describe attribution and trademark boundaries
- Business domains are published in this repo one by one; domain logic that is not published lives in a separate private repository
