# dibaso-core

**Build deterministic, agent-ready business systems.**

**On-prem first. MCP-native. Metadata-driven. Safe to extend.**

`dibaso-core` is an open framework for teams that want modern business software without accepting the usual trade-offs:

- rigid screens and menu trees
- brittle customizations
- unsafe AI wrappers around critical data
- painful upgrades
- disconnected documents, workflows, comments, and approvals

It gives you a foundation for building internal tools, ERP-class workflows, partner portals, and governed AI-assisted operations on your own infrastructure.

---

## Why dibaso-core exists

Most enterprise software is optimized for stability **until the business needs to change**.

That is the real problem.

Adding a field, changing a process, exposing data to a partner, inserting an approval step, attaching documents to decisions, or letting an AI assistant do part of the work usually creates one of two outcomes:

1. **The system resists change** and every request becomes a project.
2. **The system becomes too easy to mutate** and slowly turns into ungovernable debt.

`dibaso-core` is an attempt to build a third option:

> a framework where business software can change quickly, but only under clear rules.

That means:

- a **deterministic core** for business state
- **metadata-driven UI** instead of page-by-page hardcoding
- **extensions** instead of destructive customization
- **agent workflows** with capabilities, approvals, and evidence
- **on-prem deployment** as a first-class deployment model
- **observability, auditability, and resilience** built in from the start

---

## What makes it different

### Deterministic core, non-deterministic planning

Large models can classify, route, suggest, summarize, and propose changes.

They should **not** silently own the business.

In dibaso-core, AI can help with:
- inquiry routing
- ambiguity handling
- extension planning
- evidence gathering
- workflow assistance

But all business state changes still go through deterministic APIs, policy checks, and—when required—human approval.

### Extensions instead of customization traps

The framework treats change as a governed lifecycle:
- extension manifests
- metadata patches
- UI diffs
- MCP/tool diffs
- migrations
- generated tests
- composition plans
- activation policies

The goal is simple:

> let the software evolve without turning the next upgrade into a disaster.

### Metadata-driven UI

The frontend is designed as a rendering engine, not a pile of hand-coded forms.

List pages, card pages, tabs, sections, visibility, and personalization are driven by schema and view metadata. This makes prompt-driven and extension-driven evolution possible without rewriting the UI every time the model changes.

### On-prem first

Many business environments still need strong control over:
- identity
- storage
- infrastructure
- model serving
- integration boundaries

The framework is built around an on-prem-friendly stack and does not assume SaaS-first deployment.

### MCP-native

`dibaso-core` is built to expose deterministic capabilities to AI clients through MCP and related integration surfaces, not just through ad hoc chat wrappers.

---

## What you can build with it

Use `dibaso-core` to build:

- internal business applications
- ERP-class process modules
- partner and customer portals
- safe agent workflows
- approval-heavy operational systems
- document-aware business applications
- metadata-driven back office tools
- master-data stewardship workflows

---

## Public flagship workflow

### Customer Master Data Stewardship

The strongest public demonstration of the framework is the customer master-data workflow:

- search and open customer records through the dynamic UI shell
- detect duplicates or near-duplicates
- attach notes, LinkedIn profile metadata, and bank-account master data through the extension model
- use agent assistance to propose or validate changes
- require human confirmation where ambiguity or risk exists
- keep evidence, audit, and request traceability attached to the flow

This workflow is intentionally narrow, but it demonstrates most of the important architectural ideas in one place.

---

## What is open source, and what is not

`dibaso-core` is the **open framework**.

It includes:
- the deterministic platform patterns
- extension composition
- the dynamic UI shell
- MCP-facing server infrastructure
- shared observability and AI runtime foundations
- test harnesses, examples, and documentation

Some highly specialized services are expected to live as **proprietary external dibaso services** and be integrated through contracts, clients, mocks, and adapters.

That means the open repository should be understood as:

> the framework and integration surface, not the full private product estate.

---

## Current architecture at a glance

The framework is organized around a small number of stable ideas:

- **Core API** for deterministic business actions and metadata/data APIs
- **Agent API** for agent-facing orchestration, prompt handling, and example redesign flows
- **MCP Server** for tool access
- **UI Shell** for metadata-driven list/card rendering and omnibar interaction
- **Composition Framework** for extension/bundle planning and safe activation
- **Shared libraries** for DB, security, observability, AI runtime, examples, and testing
- **Infrastructure** for PostgreSQL, Keycloak, Garage, observability, and local secure dev

---

## Quickstart

> The exact startup profiles may vary by release. Check the technical README for the authoritative setup path.

Typical local flow:

```bash
cp .env.example .env
make up-full
```

Then open the UI shell and inspect the example flows.

For technical setup details, local dev modes, and deployment guidance, read:

- [`TECHNICAL_README.md`](../../TECHNICAL_README.md)
- [`ROADMAP.md`](../../ROADMAP.md)
- [`README_INDEX.md`](../../README_INDEX.md) if present

---

## Read this next

If you want the high-level story, stay here.

If you want the architecture, read:

- [`TECHNICAL_README.md`](../../TECHNICAL_README.md) — the technical overview
- [`ROADMAP.md`](../../ROADMAP.md) — implementation phases and current status
- `docs/agents/README.md` — how the repo guides future human and AI contributors
- `docs/examples/README.md` — example workflows and extension packages

---

## Why the project matters

The most interesting thing about business software right now is not that AI can answer questions.

It is that we are entering a world where software can:
- interpret intent
- propose structural changes
- operate workflows
- act through governed tools
- and become part of the change process itself

That raises a harder question than “how do we add AI?”

It asks:

> how do we let business software evolve, automate, and collaborate **without losing control**?

`dibaso-core` is a framework built around that question.

---

## Contributing

Contributions are welcome, especially around:

- framework hardening
- test automation
- metadata and UI rendering
- extension examples
- MCP tools/resources/prompts
- observability and runtime resilience
- documentation quality

Start here:

- `CONTRIBUTING.md`
- `CHECKLIST_INDEX.md`
- `docs/agents/README.md`

---

## Security

If you discover a security issue, use responsible disclosure.

See `SECURITY.md`.

---

## License

See the repository license and notices for usage terms.
