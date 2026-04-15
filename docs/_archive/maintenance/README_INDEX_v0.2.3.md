# README Index (v0.2.3)

This file indexes all `README.md` files found in `dibaso-core-v0.2.3` and gives humans and agents a fast map of how the repository is documented.

## Maintenance contract

- Treat this file as a **generated documentation artifact**.
- When a new `README.md` is added, removed, or materially changed, regenerate this file.
- The recommended implementation is to keep a generator script in `scripts/generate_readme_index.py`, run it locally via a pre-commit hook, and fail CI if the generated index is stale. The `pre-commit` framework is built specifically to run checks on every commit before code review, and MkDocs can surface a generated index in site navigation when you later publish docs. citeturn304166search0turn304166search14
- Suggested source-of-truth metadata to keep in every README: `Audience`, `Last reviewed`, `Purpose`, `Responsibilities / What lives here`, `Related docs`, and (where relevant) `Phase relevance`.

## How to use this index

1. Start at the **Root** section for repo-wide docs.
2. Then go to the top-level area you are changing (`apps/`, `libs/`, `packages/`, `infra/`, `examples/`, `docs/`, `tests/`).
3. For code changes, read both the component `README.md` and its `AGENT_CHECKLIST.md` (if present).
4. If the README summary below looks stale compared with the file contents, update the README **and** regenerate this index.

**Indexed README count:** 72

## Root

### `README.md`

- **Title:** dibaso-core (Apache 2.0)
- **Summary:** **dibaso-core** is an **AI-native Rapid Application Development framework** for building **chat-first, agent-enabled business software** with a **deterministic OLTP core**, **auditable autonomy**, **on-prem-ready infrastructure primitives**, and a **Python 3.14 + Rust** performance model.
- **Key sections:** Why this exists, What you get today, Phase 1 sign-off focus, Repository layout, Start here, Phase status, ...
- **Use this file for:** Repo entry point and public framework overview; authoritative for product positioning and current roadmap pointers.

## Apps

### `apps/agent_api/README.md`

- **Title:** agent_api
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** `agent_api` hosts the public orchestration examples and safe AI-facing flows for the framework. It demonstrates how prompts become plans, previews, HITL states, and deterministic follow-up actions.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Depends on, ...
- **Use this file for:** Component guide describing purpose, responsibilities, local usage, key endpoints or behaviors, dependencies, and related docs.

### `apps/agent_api/alembic/README.md`

- **Title:** agent_api Alembic migrations
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This directory holds the **service-owned Alembic migration stream** for `agent_api`.
- **Key sections:** Purpose, Rules, Typical commands, See also
- **Use this file for:** Component guide describing purpose, responsibilities, local usage, key endpoints or behaviors, dependencies, and related docs.

### `apps/core_api/README.md`

- **Title:** core_api
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** `core_api` is the deterministic backend surface for the public framework. It owns framework-level APIs, service-owned migrations, UI metadata/data endpoints, extension composition endpoints, and session bootstrap primitives.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Depends on, ...
- **Use this file for:** Component guide describing purpose, responsibilities, local usage, key endpoints or behaviors, dependencies, and related docs.

### `apps/core_api/alembic/README.md`

- **Title:** core_api Alembic migrations
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This directory holds the **service-owned Alembic migration stream** for `core_api`.
- **Key sections:** Purpose, Rules, Typical commands, See also
- **Use this file for:** Component guide describing purpose, responsibilities, local usage, key endpoints or behaviors, dependencies, and related docs.

### `apps/edge_orchestrator/README.md`

- **Title:** edge_orchestrator
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** `edge_orchestrator` is the placeholder public edge/robotics integration surface. It is intended to demonstrate how an on-prem edge service would fit into the framework without putting proprietary adapters in the public repo.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Depends on, ...
- **Use this file for:** Component guide describing purpose, responsibilities, local usage, key endpoints or behaviors, dependencies, and related docs.

### `apps/knowledge_service/README.md`

- **Title:** knowledge_service
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** `knowledge_service` is the framework-side Knowledge Plane service. It provides ingestion and retrieval scaffolding for documents, evidence traces, and search integration.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Depends on, ...
- **Use this file for:** Component guide describing purpose, responsibilities, local usage, key endpoints or behaviors, dependencies, and related docs.

### `apps/knowledge_service/alembic/README.md`

- **Title:** knowledge_service Alembic migrations
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This directory holds the **service-owned Alembic migration stream** for `knowledge_service`.
- **Key sections:** Purpose, Rules, Typical commands, See also
- **Use this file for:** Component guide describing purpose, responsibilities, local usage, key endpoints or behaviors, dependencies, and related docs.

### `apps/mcp_server/README.md`

- **Title:** mcp_server
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** `mcp_server` exposes a Model Context Protocol (MCP) surface on top of dibaso backend capabilities so external AI tools and IDEs can talk to the framework through a standard interface.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Depends on, ...
- **Use this file for:** Component guide describing purpose, responsibilities, local usage, key endpoints or behaviors, dependencies, and related docs.

### `apps/ui_shell/README.md`

- **Title:** ui_shell
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** `ui_shell` is the public SvelteKit application shell that demonstrates the metadata-driven list/card UI model, omnibar behavior, session bootstrap, and dynamic routes for dibaso.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Depends on, ...
- **Use this file for:** Component guide describing purpose, responsibilities, local usage, key endpoints or behaviors, dependencies, and related docs.

### `apps/ui_shell/tests/e2e/README.md`

- **Title:** UI end-to-end tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** Playwright-based end-to-end coverage for the SvelteKit UI shell.
- **Key sections:** Purpose, What belongs here, Rules, See also
- **Use this file for:** Component guide describing purpose, responsibilities, local usage, key endpoints or behaviors, dependencies, and related docs.

### `apps/worker/README.md`

- **Title:** worker
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** `worker` is the framework-side background execution surface. It is the right place for scheduled jobs, long-running tasks, and maintenance work that should not run on synchronous API request paths.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Depends on, ...
- **Use this file for:** Component guide describing purpose, responsibilities, local usage, key endpoints or behaviors, dependencies, and related docs.

## Libs

### `libs/dibaso_ai_runtime/README.md`

- **Title:** dibaso_ai_runtime
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** `dibaso_ai_runtime` is the shared AI-provider runtime layer for the public framework.
- **Key sections:** Purpose, Responsibilities, What this package does not do, Related docs, Testing, Phase 1 sign-off relevance
- **Use this file for:** Shared library guide describing what the package abstracts and how consuming services should use it.

### `libs/dibaso_common/README.md`

- **Title:** dibaso_common
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** `dibaso_common` is the shared Python infrastructure library for the public framework.
- **Key sections:** Purpose, Responsibilities, Important sub-areas, Example, Related docs, Phase 1 sign-off relevance
- **Use this file for:** Shared library guide describing what the package abstracts and how consuming services should use it.

### `libs/dibaso_common/src/dibaso_common/observability/README.md`

- **Title:** dibaso_common.observability
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This package contains the shared observability substrate used by dibaso backend services.
- **Key sections:** Purpose, Responsibilities, Design rule, Related docs, Phase 1 sign-off relevance
- **Use this file for:** Shared library guide describing what the package abstracts and how consuming services should use it.

### `libs/dibaso_composition/README.md`

- **Title:** dibaso_composition
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** `dibaso_composition` implements the **Core Composition Framework (CCF)** for the public repo.
- **Key sections:** Purpose, Responsibilities, Current scope, Key modules, Related docs
- **Use this file for:** Shared library guide describing what the package abstracts and how consuming services should use it.

### `libs/dibaso_examples/README.md`

- **Title:** dibaso_examples
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** `dibaso_examples` contains public, runnable example logic used to demonstrate how the framework is meant to be extended and consumed.
- **Key sections:** Purpose, Responsibilities, Typical contents, Related docs, Public flagship workflow
- **Use this file for:** Shared library guide describing what the package abstracts and how consuming services should use it.

### `libs/dibaso_rust_bindings/README.md`

- **Title:** dibaso_rust_bindings
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** `dibaso_rust_bindings` is the Python-facing binding layer for Rust code used by the framework.
- **Key sections:** Purpose, Responsibilities, Rules, Related docs
- **Use this file for:** Shared library guide describing what the package abstracts and how consuming services should use it.

### `libs/dibaso_testkit/README.md`

- **Title:** dibaso_testkit
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** `dibaso_testkit` provides testing helpers for isolated, deterministic integration and system tests.
- **Key sections:** Purpose, Responsibilities, Example uses, Related docs, Phase 1 sign-off relevance
- **Use this file for:** Shared library guide describing what the package abstracts and how consuming services should use it.

## Packages

### `packages/dibaso-chat/README.md`

- **Title:** @dibaso/chat
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** Omnibar, chat-shell, and related UI primitives for dibaso.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** Frontend package guide describing UI contracts, rendering responsibilities, and integration boundaries.

### `packages/dibaso-formatting/README.md`

- **Title:** @dibaso/formatting
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** Safe formatting and presentation-rule helpers for list/card rendering.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** Frontend package guide describing UI contracts, rendering responsibilities, and integration boundaries.

### `packages/dibaso-grid/README.md`

- **Title:** @dibaso/grid
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** Thin internal Svelte wrapper around AG Grid JavaScript core for list-heavy business views.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** Frontend package guide describing UI contracts, rendering responsibilities, and integration boundaries.

### `packages/dibaso-ui-contracts/README.md`

- **Title:** @dibaso/ui-contracts
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** Shared frontend TypeScript/Zod contracts for entity schemas, list/card view metadata, omnibar results, formatting rules, and personalization state.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** Frontend package guide describing UI contracts, rendering responsibilities, and integration boundaries.

### `packages/dibaso-ui-renderer/README.md`

- **Title:** @dibaso/ui-renderer
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** Metadata-driven card/detail rendering primitives for the dibaso UI shell.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** Frontend package guide describing UI contracts, rendering responsibilities, and integration boundaries.

## Infra

### `infra/garage/README.md`

- **Title:** infra/garage
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** Garage (S3-compatible object storage) configuration for local and on-prem development.
- **Key sections:** Purpose, Key files, Usage notes, Safety rules, Related docs
- **Use this file for:** Infrastructure/operator guide for local stack components, schema bootstrapping, or runtime support services.

### `infra/keycloak/README.md`

- **Title:** infra/keycloak
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** Reference Keycloak realm/bootstrap assets for local and on-prem development.
- **Key sections:** Purpose, Key files, Usage notes, Safety rules, Related docs
- **Use this file for:** Infrastructure/operator guide for local stack components, schema bootstrapping, or runtime support services.

### `infra/otel/README.md`

- **Title:** infra/otel
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** OpenTelemetry Collector configuration and observability-stack integration for local/on-prem development.
- **Key sections:** Purpose, Key files, Usage notes, Safety rules, Related docs
- **Use this file for:** Infrastructure/operator guide for local stack components, schema bootstrapping, or runtime support services.

### `infra/postgres/README.md`

- **Title:** infra/postgres
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This directory defines the framework-side PostgreSQL integration boundaries: - bootstrap SQL for the local stack - base schema guidance - extension layering guidance - migration ownership rules
- **Key sections:** Purpose, Important subdirectory, Design rules, Related docs
- **Use this file for:** Infrastructure/operator guide for local stack components, schema bootstrapping, or runtime support services.

### `infra/postgres/initdb/README.md`

- **Title:** infra/postgres/initdb
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** Bootstrap SQL files for local development and framework-owned base schema setup.
- **Key sections:** Purpose, Key files, Usage notes, Safety rules, Related docs
- **Use this file for:** Infrastructure/operator guide for local stack components, schema bootstrapping, or runtime support services.

## Examples

### `examples/customer_bundle_extension/README.md`

- **Title:** Customer bundle extension example
- **Summary:** This directory contains a bundle-style example showing how multiple customer-facing extensions can be composed together.
- **Key sections:** Purpose, Related docs
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_linkedin_extension/README.md`

- **Title:** Customer LinkedIn Profile Extension
- **Summary:** This extension adds a structured `linkedin_profile_url` field to customer contacts.
- **Key sections:** Why this example exists, Related folders
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_linkedin_extension/deployment/README.md`

- **Title:** customer_linkedin_extension/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This folder contains the **deployment artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_linkedin_extension/mcp/README.md`

- **Title:** customer_linkedin_extension/mcp
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This folder contains the **mcp artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_linkedin_extension/metadata/README.md`

- **Title:** customer_linkedin_extension/metadata
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This folder contains the **metadata artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_linkedin_extension/related_extensions/README.md`

- **Title:** customer_linkedin_extension/related_extensions
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This folder contains the **related_extensions artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_linkedin_extension/sql/README.md`

- **Title:** customer_linkedin_extension/sql
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This folder contains the **sql artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_linkedin_extension/tests/README.md`

- **Title:** customer_linkedin_extension/tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This folder contains the **tests artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_linkedin_extension/ui/README.md`

- **Title:** customer_linkedin_extension/ui
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This folder contains the **ui artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_master_data_pack/README.md`

- **Title:** customer-master-data-pack
- **Summary:** A curated built-in bundle that composes the public master-data extensions shipped with the framework:
- **Key sections:** Intended usage, Activation notes, Documentation note
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_master_data_pack/deployment/README.md`

- **Title:** customer_master_data_pack/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This folder contains the **deployment artifacts** for the `customer_master_data_pack` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_notes_extension/README.md`

- **Title:** Customer Notes Extension Example
- **Summary:** This example shows how **dibaso-core** handles a natural-language schema change request safely:
- **Key sections:** Alembic migration, Related docs
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_notes_extension/deployment/README.md`

- **Title:** customer_notes_extension/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This folder contains the **deployment artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_notes_extension/mcp/README.md`

- **Title:** customer_notes_extension/mcp
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This folder contains the **mcp artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_notes_extension/metadata/README.md`

- **Title:** customer_notes_extension/metadata
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This folder contains the **metadata artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_notes_extension/related_extensions/README.md`

- **Title:** customer_notes_extension/related_extensions
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This folder contains the **related_extensions artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_notes_extension/sql/README.md`

- **Title:** customer_notes_extension/sql
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This folder contains the **sql artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_notes_extension/tests/README.md`

- **Title:** customer_notes_extension/tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This folder contains the **tests artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_notes_extension/ui/README.md`

- **Title:** customer_notes_extension/ui
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This folder contains the **ui artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_vendor_bank_accounts_extension/README.md`

- **Title:** Customer & Vendor Bank Accounts Extension
- **Summary:** This extension adds a **master-data aggregate** for bank accounts to the Universal Party Model.
- **Key sections:** Security posture, Delivery posture, Notes for contributors, Related docs
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_vendor_bank_accounts_extension/deployment/README.md`

- **Title:** customer_vendor_bank_accounts_extension/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This folder contains the **deployment artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_vendor_bank_accounts_extension/mcp/README.md`

- **Title:** customer_vendor_bank_accounts_extension/mcp
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This folder contains the **mcp artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_vendor_bank_accounts_extension/metadata/README.md`

- **Title:** customer_vendor_bank_accounts_extension/metadata
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This folder contains the **metadata artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_vendor_bank_accounts_extension/security/README.md`

- **Title:** customer_vendor_bank_accounts_extension/security
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This folder contains the **security artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_vendor_bank_accounts_extension/sql/README.md`

- **Title:** customer_vendor_bank_accounts_extension/sql
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This folder contains the **sql artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_vendor_bank_accounts_extension/tests/README.md`

- **Title:** customer_vendor_bank_accounts_extension/tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This folder contains the **tests artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

### `examples/customer_vendor_bank_accounts_extension/ui/README.md`

- **Title:** customer_vendor_bank_accounts_extension/ui
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This folder contains the **ui artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** Example package guide describing a public extension or bundle and the generated artifacts that demonstrate framework behavior.

## Docs

### `docs/agents/README.md`

- **Title:** docs/agents
- **Audience:** AI agents and humans supervising agent-driven changes
- **Last reviewed:** 2026-03-19
- **Summary:** This directory contains the guidance future programming agents need in order to extend or modify the framework safely.
- **Key sections:** Purpose, Start here, What lives here, Rule, Related docs, Phase 1 sign-off planning
- **Use this file for:** Documentation index or thematic guide; usually points to deeper architecture, testing, examples, or agent instructions.

### `docs/agents/checklists/README.md`

- **Title:** docs/agents/checklists
- **Audience:** AI agents and humans supervising automated work
- **Last reviewed:** 2026-03-19
- **Summary:** This directory stores machine-readable and human-readable checklists that guide safe changes across the repository.
- **Key sections:** Purpose, Typical checklist types, Current notable checklists, Usage rule, Related docs
- **Use this file for:** Documentation index or thematic guide; usually points to deeper architecture, testing, examples, or agent instructions.

### `docs/agents/examples/README.md`

- **Title:** docs/agents/examples
- **Audience:** AI agents and humans
- **Last reviewed:** 2026-03-19
- **Summary:** This directory contains example prompts and examples that show future agents how the framework is expected to be extended.
- **Key sections:** Purpose, Typical contents, Rule, Related docs
- **Use this file for:** Documentation index or thematic guide; usually points to deeper architecture, testing, examples, or agent instructions.

### `docs/architecture/README.md`

- **Title:** docs/architecture
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This directory contains the architecture source-of-truth documents for the public framework.
- **Key sections:** Purpose, Key documents, How to use this directory, Related docs, Phase 1 sign-off planning
- **Use this file for:** Documentation index or thematic guide; usually points to deeper architecture, testing, examples, or agent instructions.

### `docs/examples/README.md`

- **Title:** docs/examples
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This directory contains narrative documentation for major public example domains and extension scenarios.
- **Key sections:** Purpose, Related docs, Phase 1 flagship workflow
- **Use this file for:** Documentation index or thematic guide; usually points to deeper architecture, testing, examples, or agent instructions.

### `docs/testing/README.md`

- **Title:** docs/testing
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This directory documents the testing philosophy and test harness patterns of the framework.
- **Key sections:** Purpose, Focus areas, Related docs, Phase 1 sign-off relevance
- **Use this file for:** Documentation index or thematic guide; usually points to deeper architecture, testing, examples, or agent instructions.

## Tests

### `tests/README.md`

- **Title:** Top-level tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** Top-level test layout for the public framework.
- **Key sections:** Purpose, What belongs here, Rules, See also, Phase 1 sign-off relevance
- **Use this file for:** Testing scope guide describing what the test area covers and how it should be used.

### `tests/integration/README.md`

- **Title:** Integration tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** Integration tests that exercise APIs, DB flows, migrations, and service interactions in a controlled environment.
- **Key sections:** Purpose, What belongs here, Rules, See also
- **Use this file for:** Testing scope guide describing what the test area covers and how it should be used.

### `tests/load/README.md`

- **Title:** Load tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** Placeholders and future scaffolding for bounded load, stress, and resilience validation.
- **Key sections:** Purpose, What belongs here, Rules, See also, Phase 1 sign-off relevance
- **Use this file for:** Testing scope guide describing what the test area covers and how it should be used.

### `tests/unit/README.md`

- **Title:** Unit tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** Fast, isolated tests for pure functions, metadata merging, formatting, planning logic, and other deterministic behavior.
- **Key sections:** Purpose, What belongs here, Rules, See also
- **Use this file for:** Testing scope guide describing what the test area covers and how it should be used.

## Crates

### `crates/README.md`

- **Title:** Rust workspace
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This directory contains the Rust workspace used for framework hot paths and Python bindings.
- **Key sections:** Purpose, Structure, Design rule, Related docs
- **Use this file for:** Rust workspace/crate documentation for low-level performance or bindings components.

### `crates/dibaso_rust_core/README.md`

- **Title:** dibaso_rust_core
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** `dibaso_rust_core` holds pure Rust implementations for performance-sensitive or low-level framework functionality.
- **Key sections:** Purpose, Responsibilities, Rules, Related docs
- **Use this file for:** Rust workspace/crate documentation for low-level performance or bindings components.

## Docker

### `docker/python/README.md`

- **Title:** docker/python
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This directory contains Python-runtime Docker build assets for the framework, including the optional free-threaded build path.
- **Key sections:** Purpose, Contents, When to use, Related docs
- **Use this file for:** Build/runtime environment documentation, especially Python base-image and build-matrix guidance.

## Compose

### `compose/README.md`

- **Title:** Local compose stack
- **Summary:** Before using this compose file, validate it:
- **Key sections:** Validate first, Basic stack, Full stack, Notes, Full observability profile
- **Use this file for:** Local deployment instructions for the multi-service stack.

## Scripts

### `scripts/README.md`

- **Title:** scripts
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This directory contains operational helper scripts for local development, release packaging, artifact verification, lockfile checks, and convenience tooling.
- **Key sections:** Purpose, Important scripts, Rule, Related docs
- **Use this file for:** Utility script index and usage guide.

## Wasm

### `wasm/README.md`

- **Title:** wasm
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-03-19
- **Summary:** This directory is the public placeholder for future **Wasm Skills runtime** work.
- **Key sections:** Purpose, Current status, Why this directory exists, Related docs
- **Use this file for:** Wasm/skills placeholder or design-space documentation.

## Recommended implementation in the repository

To keep this index accurate with minimal maintenance overhead:

1. **Add a generator script** at `scripts/generate_readme_index.py` that scans the repository, extracts README metadata, and rewrites this file deterministically.
2. **Add a pre-commit hook** so README changes regenerate the index automatically before commit. The `pre-commit` framework is specifically designed to run hooks on every commit and catch issues before review. citeturn304166search0
3. **Add a CI check** that runs the generator and fails if `git diff --exit-code` shows the index is stale.
4. **Optional docs-site integration:** if you publish docs with MkDocs, add the generated index to the nav so humans can browse it easily; MkDocs supports explicit navigation configuration via `nav:` in `mkdocs.yml`. citeturn304166search6turn304166search14
5. **Do not hand-edit this file** except to fix generator bugs; otherwise treat the generator output as authoritative.
