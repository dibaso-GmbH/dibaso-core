# TECHNICAL README — dibaso-core

This document is the **technical entry point** for `dibaso-core`.

Use it when you want to understand:
- how the repository is structured
- what is implemented vs planned
- what the framework owns vs what is integrated as external services
- how the dynamic UI, extension model, and agent/runtime surfaces fit together
- how to run the stack locally
- how to extend it safely

If you want the short, high-level pitch instead, read [`README.md`](../../README.md).

---

## 1. Technical thesis

`dibaso-core` is a framework for **deterministic, agent-ready business systems**.

Its architectural thesis is:

1. **Business writes must remain deterministic**.
2. **AI should assist planning, routing, extraction, and ambiguity handling**, not bypass the rules.
3. **The software itself must be able to evolve under governance**.
4. **UI, tools, and schemas should be metadata-driven wherever possible**.
5. **On-prem deployment must be a first-class citizen**.

This leads to a framework with five major concerns:

- deterministic APIs
- dynamic UI generation
- extension composition
- observability and runtime resilience
- secure integration with specialized services

---

## 2. Repository structure

The repository is intentionally modular.

### Top-level layout

```text
apps/       Deployable services and shells
libs/       Shared Python framework libraries
packages/   Frontend/shared UI packages
crates/     Rust core crates and bindings
infra/      Infrastructure configuration and local runtime support
examples/   Public example extensions, bundles, and workflows
docs/       Architecture, maintenance, testing, and agent guidance
scripts/    Packaging, verification, and maintenance tooling
```

### Main applications

- `apps/core_api/`
  - deterministic business and framework APIs
  - session/bootstrap endpoints
  - metadata/data APIs for UI
  - extension composition APIs
  - push APIs and example domain routes

- `apps/agent_api/`
  - agent-facing orchestration and example prompt flows
  - AI runtime demo paths
  - redesign/extension preview flows

- `apps/mcp_server/`
  - MCP tool surface for deterministic operations and public examples

- `apps/ui_shell/`
  - SvelteKit application shell
  - metadata-driven list/card rendering
  - omnibar, drawers, approval surfaces, push panel

- `apps/worker/`
  - background/heartbeat-oriented operational scaffold
  - intended home for more asynchronous framework jobs over time

- `apps/knowledge_service/`
  - should be treated as an integration boundary / façade layer for specialized external knowledge capabilities when applicable

- `apps/edge_orchestrator/`
  - placeholder integration boundary for future robotics/edge work

### Shared libraries

- `libs/dibaso_common/`
  - DB helpers, security helpers, error model, observability, shared runtime utilities

- `libs/dibaso_ai_runtime/`
  - shared AI provider/runtime resilience layer

- `libs/dibaso_composition/`
  - extension and bundle composition planning layer

- `libs/dibaso_examples/`
  - runnable public examples and example routers

- `libs/dibaso_testkit/`
  - test infrastructure, ephemeral DB support, OpenAI-compatible mocks

- `libs/dibaso_rust_bindings/`
  - Python bindings to Rust helpers

### Frontend packages

- `packages/dibaso-grid/`
- `packages/dibaso-ui-renderer/`
- `packages/dibaso-ui-contracts/`
- `packages/dibaso-chat/`
- `packages/dibaso-formatting/`

These keep the UI shell modular and make the dynamic rendering model reusable.

---

## 3. Core architectural layers

## 3.1 Deterministic core

The deterministic core is the part that owns truth and writes.

Responsibilities:
- domain-safe API actions
- policy-aware writes
- metadata/data APIs for UI
- approval hooks
- extension lifecycle governance
- persistence and audit integration

Today, this is centered around `core_api` plus shared libraries.

---

## 3.2 Agent-facing layer

The framework supports prompts and agent flows, but those do **not** replace deterministic APIs.

Responsibilities:
- classify prompt category
- route to the correct workflow surface
- call deterministic tools
- request approvals where required
- attach evidence and correlation metadata

Today, this is represented by:
- `agent_api`
- `mcp_server`
- shared AI runtime and observability libraries

---

## 3.3 Dynamic UI layer

The UI shell is not a giant collection of hand-built forms.

It is designed as a **metadata-driven rendering engine** with:
- list pages
- card pages
- tabs and sections
- role profiles
- user personalization
- omnibar / chat / command entry

The backend provides:
- entity schema
- list/card view schema
- user preferences
- role profiles
- UI data payloads

The frontend composes those into the running UI.

---

## 3.4 Extension and composition layer

This is one of the most distinctive parts of the framework.

The framework treats change as a first-class lifecycle:
- extension packages
- bundle manifests
- metadata diffs
- UI diffs
- MCP/tool diffs
- migrations
- generated tests
- composition planning

The current public examples show this for:
- customer notes
- LinkedIn profile URL
- customer/vendor bank account master data
- bundled customer master data packages

The Core Composition Framework (`dibaso_composition`) is real, but still more planning-oriented than fully activation-complete in current public form.

---

## 3.5 Observability and AI runtime

The repo includes a growing shared substrate for:
- request correlation (`x-request-id`, trace propagation)
- metrics (`/metrics`)
- JSON logging
- audit trace binding
- AI runtime policies
  - retries
  - deadlines
  - circuit breaking
  - concurrency guards
  - fallback strategy foundations

This area is actively evolving and is central to the framework’s credibility as a safe agent-ready runtime.

---

## 4. What is open source vs what is integrated externally

This is very important.

`dibaso-core` is the **framework**.

It should be understood as owning:
- deterministic platform patterns
- extension lifecycle
- metadata/UI generation model
- MCP integration surfaces
- observability/runtime foundations
- examples, docs, tests, and local infrastructure support

Some highly specialized services may remain **proprietary external dibaso services** and be integrated through:
- contracts
- clients
- mocks
- adapters/facades
- configuration
- observability propagation

That means the public repo should not be expected to contain every deep domain or retrieval engine implementation.

It should contain the **framework-level integration surface** for them.

---

## 5. Current flagship public slice

The public flagship workflow is:

## Customer Master Data Stewardship

This is the best current slice of the architecture because it exercises:
- metadata-driven UI
- deterministic business APIs
- agent-assisted ambiguity handling
- MCP tools
- extension package examples
- evidence and audit directions
- field and aggregate evolution over time

It is intentionally narrower than a full ERP domain, but it proves many of the framework’s core ideas.

---

## 6. Current implementation status by phase

Use `ROADMAP.md` as the source of truth for phase status.

### Practical summary
- **Phase 0** — signed off
- **Phase 1** — in active sign-off/hardening territory, centered on the public flagship and runtime quality
- **Phase 2** — composition, dynamic UI, and extension lifecycle are real, but not fully hardened operationally
- **Phase 3** — collaboration core started conceptually and partially in substrate form
- later phases remain planned

When in doubt, prefer:
1. `ROADMAP.md`
2. `docs/maintenance/PHASE1_SIGNOFF_PLAN.md` (or current maintenance docs)
3. component READMEs and checklists

---

## 7. Local development modes

The framework should support two kinds of local development:

### `dev_fast`
- `http://localhost`
- minimal friction
- good for day-to-day coding

### `dev_secure`
- local HTTPS with development certificates and proxying
- used for auth, service worker, PWA, push, and realistic browser-security testing

Use the infrastructure docs and compose docs for the exact current setup.

---

## 8. Build and packaging discipline

The repository expects disciplined build behavior:
- Python workspace lockfile: `uv.lock`
- frontend workspace lockfile: `pnpm-lock.yaml`
- runtime + migrator image targets for Python services
- release packaging that excludes generated junk
- release verification before distribution

If you are modifying build or packaging behavior, check:
- `scripts/README.md`
- release verification scripts
- `docker/python/BUILD_MATRIX.md`

---

## 9. Security model (high level)

The framework’s intended security model is layered:

### Identity and coarse auth
Handled through Keycloak and token-based identity surfaces.

### Domain authorization
Handled inside dibaso through:
- tenant and group scoping
- row/field/action rules
- internal vs external boundaries
- capability-driven execution

### Prompt and agent safety
The intended direction is:
- prompt category routing
- capability checks
- deterministic tool execution
- least privilege
- HITL where required
- strong observability and evidence

This is an active area of design and hardening.

---

## 10. Testing model

The framework is designed to avoid the classic shared-test-data trap.

Testing is based around:
- ephemeral or isolated DB setups
- reusable testkit helpers
- integration tests that exercise APIs and extension flows
- unit tests for shared libraries and runtime policies
- frontend checks and selected E2E surfaces

The `dibaso_testkit` package is a major part of this strategy.

---

## 11. Extension model in practice

A typical extension in the public repo includes:
- `extension.manifest.json`
- metadata patch files
- UI schema diffs
- MCP tool diffs
- migration artifacts
- generated tests
- deployment plan docs
- security docs where relevant

Bundles then compose multiple extensions into a coherent package.

This is the framework’s answer to one of the hardest enterprise-software problems:

> how do you let the software change without turning future upgrades into chaos?

---

## 12. What contributors should read first

### If you are a human contributor
Start with:
- `README.md`
- `ROADMAP.md`
- `CHECKLIST_INDEX.md`
- `CONTRIBUTING.md`
- the README and AGENT checklist for the component you want to touch

### If you are an AI coding agent
Start with:
- `docs/agents/README.md`
- `CHECKLIST_INDEX.md`
- the relevant `AGENT_CHECKLIST.md`
- the maintenance/sign-off plan for the current phase

### If you want examples
Read:
- `docs/examples/README.md`
- example package READMEs under `examples/`

---

## 13. What not to assume

Do **not** assume that:
- every app folder is fully mature just because it exists
- every roadmap phase is fully complete just because the concept is documented
- all deep proprietary service logic is meant to live in this repo
- prompt handling is a substitute for deterministic authorization or audit

The repo includes:
- strong real components
- example-driven public slices
- scaffolds for future capabilities
- and some intentionally externalized boundaries

Understanding those boundaries is essential.

---

## 14. Best next steps for a new contributor

If you want to contribute effectively:

1. pick one subsystem
2. read its README and AGENT checklist
3. identify whether it is:
   - production-critical core
   - public flagship example
   - integration boundary
   - future scaffold
4. verify which roadmap phase it belongs to
5. update docs and tests together with code

That discipline matters more in dibaso-core than in a typical repo, because the framework is explicitly trying to support both human and AI-assisted change safely.

---

## 15. Key files to know

- `README.md`
- `ROADMAP.md`
- `CHECKLIST_INDEX.md`
- `CONTRIBUTING.md`
- `SECURITY.md`
- `docs/agents/README.md`
- `docs/architecture/README.md`
- `docs/testing/README.md`
- `docs/examples/README.md`
- component `README.md` and `AGENT_CHECKLIST.md`

---

## 16. Closing note

The best way to understand `dibaso-core` is not as a finished ERP.

It is better understood as:

> a serious framework for deterministic, agent-ready business software — one that is already real in important places, still evolving in others, and intentionally opinionated about safety, governance, and change.

Use the main README for the pitch.
Use this document for the architecture.
Use the roadmap for status.
Use the component docs and checklists when changing code.
