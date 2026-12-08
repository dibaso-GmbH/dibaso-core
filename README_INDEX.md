# README Index

This file indexes all `README.md` files in the repository and summarizes what each one contains so humans and agents can quickly understand how the repo is documented.

**Generated:** 2026-12-08 20:06 UTC

## Maintenance contract

- Treat this file as a **generated artifact**.
- Regenerate it whenever a `README.md` is added, removed, renamed, or materially changed.
- Recommended repo implementation: run this generator in a pre-commit hook and in CI, and fail the build if the generated file differs from the checked-in copy.
- Prefer a small, consistent metadata block in every README: `Audience`, `Last reviewed`, `Purpose`, `Responsibilities / What lives here`, `Related docs`, and `Phase relevance` where applicable.

**Indexed README.md count:** 672

## Root

### [README.md](README.md)
- **Title:** dibaso-core (Apache 2.0)
- **Audience:** Contributors, integrators, AI agents | **Last reviewed:** 2026-05-29
- **Last reviewed:** 2026-05-29
- **Summary:** dibaso-core is an open framework for building deterministic, agent-ready business applications. It provides metadata-driven UI, MCP-native tool surfaces, governed extension composition, and a fully self-hostable stack — so teams can ship business software that is safe to extend, safe for AI, and safe to run on-prem.
- **Key sections:** North Star, Try it, Run And Test Locally, Purpose, Why this exists, What makes it different, …
- **Use this file for:** repo entry point and high-level product/framework overview

## Apps

### [apps/agent_api/README.md](apps/agent_api/README.md)
- **Title:** agent_api
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `agent_api` hosts the public orchestration examples and safe AI-facing flows for the framework. It demonstrates how prompts become plans, previews, HITL states, and deterministic follow-up actions.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Demo endpoints, …
- **Use this file for:** component/service guide with responsibilities, local usage, and related docs

### [apps/agent_api/alembic/README.md](apps/agent_api/alembic/README.md)
- **Title:** agent_api Alembic migrations
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds the **service-owned Alembic migration stream** for `agent_api`.
- **Key sections:** Purpose, Rules, Typical commands, See also
- **Use this file for:** component/service guide with responsibilities, local usage, and related docs

### [apps/core_api/README.md](apps/core_api/README.md)
- **Title:** core_api
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `core_api` is the deterministic backend surface for the public framework. It owns framework-level APIs, service-owned migrations, UI metadata/data endpoints, extension composition endpoints, and session bootstrap primitives.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Depends on, …
- **Use this file for:** component/service guide with responsibilities, local usage, and related docs

### [apps/core_api/alembic/README.md](apps/core_api/alembic/README.md)
- **Title:** core_api Alembic migrations
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds the **service-owned Alembic migration stream** for `core_api`.
- **Key sections:** Purpose, Migration layout, Rules, Typical commands, See also
- **Use this file for:** component/service guide with responsibilities, local usage, and related docs

### [apps/edge_gateway/README.md](apps/edge_gateway/README.md)
- **Title:** edge_gateway
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `edge_gateway` is a **scaffold/placeholder** for the public edge/robotics integration surface. It is intended to demonstrate how an on-prem edge service would fit into the framework without putting proprietary adapters in the public repo.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Depends on, …
- **Use this file for:** component/service guide with responsibilities, local usage, and related docs

### [apps/enterprise_core_gateway/README.md](apps/enterprise_core_gateway/README.md)
- **Title:** enterprise_core_gateway
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `enterprise_core_gateway` is an **optional infrastructure-layer proxy/facade** for the external **ORPRA.AI Enterprise Core** RAG service. It delegates all operations to `EnterpriseCoreClient` — it does not implement any RAG logic itself.
- **Key sections:** Purpose, When to deploy the gateway, Routing model, Responsibilities, What this component does NOT own, Local usage, …
- **Use this file for:** component/service guide with responsibilities, local usage, and related docs

### [apps/enterprise_core_gateway/alembic/README.md](apps/enterprise_core_gateway/alembic/README.md)
- **Title:** enterprise_core_gateway Alembic migrations
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds the **service-owned Alembic migration stream** for `enterprise_core_gateway`.
- **Key sections:** Purpose, Rules, Typical commands, See also
- **Use this file for:** component/service guide with responsibilities, local usage, and related docs

### [apps/job_worker/README.md](apps/job_worker/README.md)
- **Title:** job_worker
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `job_worker` is a **scaffold** for the framework-side background execution surface. It is the right place for scheduled jobs, long-running tasks, and maintenance work that should not run on synchronous API request paths.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Job contract, …
- **Use this file for:** component/service guide with responsibilities, local usage, and related docs

### [apps/mcp_server/README.md](apps/mcp_server/README.md)
- **Title:** mcp_server
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-11-23
- **Summary:** `mcp_server` exposes a Model Context Protocol (MCP) surface on top of dibaso backend capabilities so external AI tools and IDEs can talk to the framework through a standard interface.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Registered tools, …
- **Use this file for:** component/service guide with responsibilities, local usage, and related docs

### [apps/mocks/enterprise_core_mock/README.md](apps/mocks/enterprise_core_mock/README.md)
- **Title:** enterprise_core_mock
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Contract-compliant mock of the external **ORPRA.AI Enterprise Core** RAG service. This mock simulates the Enterprise Core API for local development and CI testing, returning deterministic responses that match the public contract DTOs.
- **Key sections:** Purpose, Classification, What this is, Endpoints, Error modes, Port, …
- **Use this file for:** component/service guide with responsibilities, local usage, and related docs

### [apps/ui_shell/README.md](apps/ui_shell/README.md)
- **Title:** ui_shell
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `ui_shell` is the public SvelteKit application shell that demonstrates the metadata-driven list/card UI model, omnibar behavior, session bootstrap, and dynamic routes for dibaso.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Collaboration UI components, Workflow UI pages, …
- **Use this file for:** component/service guide with responsibilities, local usage, and related docs

### [apps/ui_shell/tests/e2e/README.md](apps/ui_shell/tests/e2e/README.md)
- **Title:** UI end-to-end tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Playwright-based end-to-end coverage for the SvelteKit UI shell.
- **Key sections:** Purpose, What belongs here, Rules, See also
- **Use this file for:** component/service guide with responsibilities, local usage, and related docs

## Libs

### [libs/dibaso_address/README.md](libs/dibaso_address/README.md)
- **Title:** dibaso_address
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-12-08
- **Summary:** Resolves postal addresses to official reference ids: country providers, sources, import and a deterministic resolver. - **Street key** (`street.py`): `split_street_line` and the language-neutral `street_key`
- **Key sections:** Purpose, Configuration, Data and attribution, Dependencies, Related docs
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_ai_runtime/README.md](libs/dibaso_ai_runtime/README.md)
- **Title:** dibaso_ai_runtime
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_ai_runtime` is the shared AI-provider runtime layer for the public framework. It provides: - provider abstraction
- **Key sections:** Purpose, Responsibilities, What this package does not do, Related docs, Testing, Milestone status
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_collaboration/README.md](libs/dibaso_collaboration/README.md)
- **Title:** dibaso_collaboration
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_collaboration` is the shared collaboration library for the Collaboration Foundation. It contains contracts, domain models, repository functions, authorization helpers, event wrappers, and service orchestration — consumed by `core_api` routes and `job_worker` jobs.
- **Key sections:** Purpose, Responsibilities, Key modules, Related docs
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_common/README.md](libs/dibaso_common/README.md)
- **Title:** dibaso_common
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_common` is the shared Python infrastructure library for the public framework.
- **Key sections:** Purpose, Responsibilities, Important sub-areas, Example, Related docs, Milestone status
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_common/src/dibaso_common/observability/README.md](libs/dibaso_common/src/dibaso_common/observability/README.md)
- **Title:** dibaso_common.observability
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This package contains the shared observability substrate used by dibaso backend services.
- **Key sections:** Purpose, Responsibilities, Design rule, Related docs, Milestone status
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_composition/README.md](libs/dibaso_composition/README.md)
- **Title:** dibaso_composition
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_composition` implements the **Core Composition Framework (CCF)** for the public repo.
- **Key sections:** Purpose, Responsibilities, Current scope, Key modules, Related docs, Event envelope integration
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_enterprise_core_client/README.md](libs/dibaso_enterprise_core_client/README.md)
- **Title:** dibaso_enterprise_core_client
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Canonical typed client for the **Enterprise Core** external service boundary. Applications use this client directly to communicate with the Enterprise Core RAG service — the `DIBASO_ENTERPRISE_CORE_BASE_URL` environment variable determines the target (real service,
- **Key sections:** Purpose, Classification, Routing model, Resilience, Usage, Related docs, …
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_enterprise_core_contracts/README.md](libs/dibaso_enterprise_core_contracts/README.md)
- **Title:** dibaso_enterprise_core_contracts
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Public typed contracts (Pydantic models) for the **Enterprise Core** external service boundary. These models define the data shapes exchanged between dibaso-core applications and the external ORPRA.AI Enterprise Core RAG service.
- **Key sections:** Purpose, Classification, What lives here, What does NOT live here, Usage, Related docs
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_examples/README.md](libs/dibaso_examples/README.md)
- **Title:** dibaso_examples
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_examples` contains public, runnable example logic used to demonstrate how the framework is meant to be extended and consumed. This library is the **runtime home** for example domains — it provides the actual routers, metadata, and endpoints that power the example scenarios.
- **Key sections:** Purpose, Responsibilities, Typical contents, Public flagship workflow, Related docs
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_query_catalog/README.md](libs/dibaso_query_catalog/README.md)
- **Title:** dibaso_query_catalog
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This library implements the core query catalog pipeline: - **Compiler** (`compiler.py`): Turns `QuerySpec` definitions into compiled `QueryContract` entries stored in `platform.query_catalog`. - **Repository** (`repository.py`): Async CRUD for `platform.query_catalog` and `platform.query_catalog_audit`.
- **Key sections:** Purpose, Dependencies, Related docs
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_query_contracts/README.md](libs/dibaso_query_contracts/README.md)
- **Title:** dibaso_query_contracts
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This library defines the shared data contracts used across the query catalog pipeline: - **Enumerations**: `QueryClass`, `ProjectionMode`, `OwnerKind`, `BundleMode`, `FieldClassification`, `VisibilityScope`, `MaskingPolicy` - **Catalog entries**: `ColumnCatalogEntry`, `RelationshipCatalogEntry`
- **Key sections:** Purpose, Usage, Dependencies, Related docs
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_query_introspection/README.md](libs/dibaso_query_introspection/README.md)
- **Title:** dibaso_query_introspection
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This library scans metadata sources and produces `ColumnCatalogEntry` and `RelationshipCatalogEntry` objects: - **sqlalchemy_scan** (`sqlalchemy_scan.py`): Scans SQLAlchemy `MetaData` objects (framework + example), reads `Column.info` dicts, emits catalog entries. - **extension_scan** (`extension_scan.py`): Scans CCF extension snapshots for extension-owned columns and relationships.
- **Key sections:** Purpose, Dependencies, Related docs
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_rust_bindings/README.md](libs/dibaso_rust_bindings/README.md)
- **Title:** dibaso_rust_bindings
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_rust_bindings` is the Python-facing binding layer for Rust code used by the framework.
- **Key sections:** Purpose, Responsibilities, Rules, Exposed surface (current), Related docs
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_testkit/README.md](libs/dibaso_testkit/README.md)
- **Title:** dibaso_testkit
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_testkit` provides testing helpers for isolated, deterministic integration and system tests.
- **Key sections:** Purpose, Responsibilities, Example uses, Related docs, Milestone status
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_ui_runtime/README.md](libs/dibaso_ui_runtime/README.md)
- **Title:** dibaso_ui_runtime
- **Audience:** ⚠ missing
- **Last reviewed:** ⚠ missing
- **Summary:** Framework-level generic entity UI runtime for the dibaso platform.
- **Purpose section:** ⚠ missing
- **Key sections:** Status, Public surface, Generic delete routes
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_workflows/README.md](libs/dibaso_workflows/README.md)
- **Title:** dibaso_workflows
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** production-ready native track (N0–N6, N9, N10 complete — see `_devel/130_native_vs_temporal.yaml`)
- **Purpose section:** ⚠ missing
- **Key sections:** TL;DR, Why another workflow engine?, Architecture at a glance, Module map, The deterministic zone (and why it matters), Status, outcome, and i18n — one source of truth, …
- **Use this file for:** shared library guide describing abstractions and intended consumers

## Packages

### [packages/dibaso-chat/README.md](packages/dibaso-chat/README.md)
- **Title:** @dibaso/chat
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Omnibar, chat-shell, and related UI primitives for dibaso.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** frontend package guide describing contracts, rendering, and integration boundaries

### [packages/dibaso-formatting/README.md](packages/dibaso-formatting/README.md)
- **Title:** @dibaso/formatting
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Safe formatting and presentation-rule helpers for list/card rendering.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** frontend package guide describing contracts, rendering, and integration boundaries

### [packages/dibaso-grid/README.md](packages/dibaso-grid/README.md)
- **Title:** @dibaso/grid
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Thin internal Svelte wrapper around AG Grid JavaScript core for list-heavy business views.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** frontend package guide describing contracts, rendering, and integration boundaries

### [packages/dibaso-ui-contracts/README.md](packages/dibaso-ui-contracts/README.md)
- **Title:** @dibaso/ui-contracts
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Shared frontend TypeScript/Zod contracts for entity schemas, list/card view metadata, omnibar results, formatting rules, and personalization state.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** frontend package guide describing contracts, rendering, and integration boundaries

### [packages/dibaso-ui-renderer/README.md](packages/dibaso-ui-renderer/README.md)
- **Title:** @dibaso/ui-renderer
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Metadata-driven card/detail rendering primitives for the dibaso UI shell.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** frontend package guide describing contracts, rendering, and integration boundaries

## Infra

### [infra/ai/README.md](infra/ai/README.md)
- **Title:** infra/ai
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds AI-related infrastructure configuration files for local and on-prem development — primarily model registry definitions used by the AI runtime layer.
- **Key sections:** Purpose, Contents, Configured providers, Current status, Relationship to AI runtime, Configuration precedence, …
- **Use this file for:** infrastructure/operator guide for local stack components and runtime support

### [infra/caddy/README.md](infra/caddy/README.md)
- **Title:** infra/caddy
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the Caddy reverse-proxy configuration and Dockerfile used for local HTTPS (dev-secure mode) in the compose stack.
- **Key sections:** Purpose, Contents, How local HTTPS / dev-secure mode uses these files, What not to edit casually, Related docs
- **Use this file for:** infrastructure/operator guide for local stack components and runtime support

### [infra/garage/README.md](infra/garage/README.md)
- **Title:** infra/garage
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Garage (S3-compatible object storage) configuration for local and on-prem development. Garage serves as the framework's object-storage abstraction layer for artifacts, evidence, and reports.
- **Key sections:** Purpose, Key files, Role in framework, Current maturity, Runtime defaults (local compose), Automatic bootstrap in compose, …
- **Use this file for:** infrastructure/operator guide for local stack components and runtime support

### [infra/grafana/README.md](infra/grafana/README.md)
- **Title:** infra/grafana
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains Grafana dashboard definitions for the framework's local observability stack.
- **Key sections:** Purpose, Contents, How dashboards are provisioned, Relationship to observability plan, Related docs
- **Use this file for:** infrastructure/operator guide for local stack components and runtime support

### [infra/keycloak/README.md](infra/keycloak/README.md)
- **Title:** infra/keycloak
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Reference Keycloak realm/bootstrap assets for local and on-prem development. This directory provides the identity provider configuration used by the compose stack.
- **Key sections:** Purpose, Key files, Realm export purpose, Local dev assumptions, Security warnings, Related docs
- **Use this file for:** infrastructure/operator guide for local stack components and runtime support

### [infra/otel/README.md](infra/otel/README.md)
- **Title:** infra/otel
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** OpenTelemetry Collector configuration and observability-stack integration for local/on-prem development. The OTEL Collector is the central telemetry pipeline for the framework.
- **Key sections:** Purpose, Key files, OTEL Collector role, Trace / metric / log expectations, Validation, Safety rules, …
- **Use this file for:** infrastructure/operator guide for local stack components and runtime support

### [infra/postgres/README.md](infra/postgres/README.md)
- **Title:** infra/postgres
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory defines the framework-side PostgreSQL integration boundaries: - bootstrap SQL for the local stack - base schema guidance
- **Key sections:** Purpose, Important subdirectory, Design rules, Related docs
- **Use this file for:** infrastructure/operator guide for local stack components and runtime support

### [infra/postgres/initdb/README.md](infra/postgres/initdb/README.md)
- **Title:** infra/postgres/initdb
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Bootstrap SQL files for local development and framework-owned base schema setup.
- **Key sections:** Purpose, Key files, Usage notes, Safety rules, Related docs
- **Use this file for:** infrastructure/operator guide for local stack components and runtime support

### [infra/prometheus/README.md](infra/prometheus/README.md)
- **Title:** infra/prometheus
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains Prometheus scrape configuration and alert rules for local development and observability validation.
- **Key sections:** Purpose, Contents, Scrape config, Alert rules, How to validate locally, Related docs
- **Use this file for:** infrastructure/operator guide for local stack components and runtime support

## Examples

### [examples/customer_bundle_extension/README.md](examples/customer_bundle_extension/README.md)
- **Title:** Customer bundle extension example
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains a bundle-style example showing how multiple customer-facing extensions can be composed together into a single deployable unit. Use this example to understand: - extension bundle shape and manifest structure
- **Key sections:** Purpose, What's included, Relationship to customer_master_data_pack, Related docs
- **Use this file for:** public example or extension package guide showing generated artifacts and intended usage

### [examples/customer_linkedin_extension/README.md](examples/customer_linkedin_extension/README.md)
- **Title:** Customer LinkedIn Profile Extension
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This extension adds a structured `linkedin_profile_url` field to customer contacts. It demonstrates: - a field extension with validation semantics
- **Key sections:** Purpose, Why this example exists, Related docs, Related folders
- **Use this file for:** public example or extension package guide showing generated artifacts and intended usage

  <details><summary>7 subfolder README(s): deployment, mcp, metadata, related_extensions, sql, tests, ui</summary>

  - [examples/customer_linkedin_extension/deployment/README.md](examples/customer_linkedin_extension/deployment/README.md)
  - [examples/customer_linkedin_extension/mcp/README.md](examples/customer_linkedin_extension/mcp/README.md)
  - [examples/customer_linkedin_extension/metadata/README.md](examples/customer_linkedin_extension/metadata/README.md)
  - [examples/customer_linkedin_extension/related_extensions/README.md](examples/customer_linkedin_extension/related_extensions/README.md)
  - [examples/customer_linkedin_extension/sql/README.md](examples/customer_linkedin_extension/sql/README.md)
  - [examples/customer_linkedin_extension/tests/README.md](examples/customer_linkedin_extension/tests/README.md)
  - [examples/customer_linkedin_extension/ui/README.md](examples/customer_linkedin_extension/ui/README.md)

  </details>

### [examples/customer_master_data_pack/README.md](examples/customer_master_data_pack/README.md)
- **Title:** customer-master-data-pack
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** A curated built-in bundle that composes the public master-data extensions shipped with the framework: - `customer-notes` - `customer-linkedin-profile`
- **Key sections:** Purpose, Intended usage, Activation notes, Documentation note, Contents, Related docs
- **Use this file for:** public example or extension package guide showing generated artifacts and intended usage

  <details><summary>2 subfolder README(s): deployment, seed</summary>

  - [examples/customer_master_data_pack/deployment/README.md](examples/customer_master_data_pack/deployment/README.md)
  - [examples/customer_master_data_pack/seed/README.md](examples/customer_master_data_pack/seed/README.md)

  </details>

### [examples/customer_master_data_stewardship/README.md](examples/customer_master_data_stewardship/README.md)
- **Title:** Customer Master Data Stewardship — Flagship Workflow
- **Audience:** Contributors, integrators, AI agents | **Last reviewed:** 2026-05-28
- **Last reviewed:** 2026-05-28
- **Summary:** This is the **primary public flagship workflow** for the dibaso-core framework. It exercises the full stack end-to-end — deterministic APIs, metadata-driven UI, MCP tools, agent routing, HITL ambiguity handling, evidence, and extensions — through a single coherent customer master-data stewardship story.
- **Key sections:** Purpose, What this directory contains, Why this is the flagship workflow, Quick start, Entry points, Ambiguity scenarios in seed data, …
- **Use this file for:** public example or extension package guide showing generated artifacts and intended usage

### [examples/customer_notes_extension/README.md](examples/customer_notes_extension/README.md)
- **Title:** Customer Notes Extension Example
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This example shows how **dibaso-core** handles a natural-language schema change request safely: The example demonstrates five generated artifacts: 1. metadata patches
- **Key sections:** Purpose, Alembic migration, Related docs
- **Use this file for:** public example or extension package guide showing generated artifacts and intended usage

  <details><summary>7 subfolder README(s): deployment, mcp, metadata, related_extensions, sql, tests, ui</summary>

  - [examples/customer_notes_extension/deployment/README.md](examples/customer_notes_extension/deployment/README.md)
  - [examples/customer_notes_extension/mcp/README.md](examples/customer_notes_extension/mcp/README.md)
  - [examples/customer_notes_extension/metadata/README.md](examples/customer_notes_extension/metadata/README.md)
  - [examples/customer_notes_extension/related_extensions/README.md](examples/customer_notes_extension/related_extensions/README.md)
  - [examples/customer_notes_extension/sql/README.md](examples/customer_notes_extension/sql/README.md)
  - [examples/customer_notes_extension/tests/README.md](examples/customer_notes_extension/tests/README.md)
  - [examples/customer_notes_extension/ui/README.md](examples/customer_notes_extension/ui/README.md)

  </details>

### [examples/customer_vendor_bank_accounts_extension/README.md](examples/customer_vendor_bank_accounts_extension/README.md)
- **Title:** Customer & Vendor Bank Accounts Extension
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This extension adds a **master-data aggregate** for bank accounts to the Universal Party Model. It supports: - multiple bank accounts per party
- **Key sections:** Purpose, Security posture, Delivery posture, Notes for contributors, Related docs
- **Use this file for:** public example or extension package guide showing generated artifacts and intended usage

  <details><summary>7 subfolder README(s): deployment, mcp, metadata, security, sql, tests, ui</summary>

  - [examples/customer_vendor_bank_accounts_extension/deployment/README.md](examples/customer_vendor_bank_accounts_extension/deployment/README.md)
  - [examples/customer_vendor_bank_accounts_extension/mcp/README.md](examples/customer_vendor_bank_accounts_extension/mcp/README.md)
  - [examples/customer_vendor_bank_accounts_extension/metadata/README.md](examples/customer_vendor_bank_accounts_extension/metadata/README.md)
  - [examples/customer_vendor_bank_accounts_extension/security/README.md](examples/customer_vendor_bank_accounts_extension/security/README.md)
  - [examples/customer_vendor_bank_accounts_extension/sql/README.md](examples/customer_vendor_bank_accounts_extension/sql/README.md)
  - [examples/customer_vendor_bank_accounts_extension/tests/README.md](examples/customer_vendor_bank_accounts_extension/tests/README.md)
  - [examples/customer_vendor_bank_accounts_extension/ui/README.md](examples/customer_vendor_bank_accounts_extension/ui/README.md)

  </details>

### [examples/workflows/README.md](examples/workflows/README.md)
- **Title:** Workflow Examples
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Sample workflow definitions for the `dibaso_workflows` DSL. Each YAML file is valid against `WorkflowDefinitionDSL` and can be used as a starting point for your own workflows.
- **Purpose section:** ⚠ missing
- **Key sections:** Catalog, Validate a definition, Run a definition end-to-end (in-process), Test timer / retry behavior in microseconds, Replaying an existing run, Related docs
- **Use this file for:** public example or extension package guide showing generated artifacts and intended usage

## Docs

### [docs/_archive/README.md](docs/_archive/README.md)
- **Title:** docs/_archive
- **Audience:** Contributors, maintainers, AI agents | **Last reviewed:** 2026-05-28
- **Last reviewed:** 2026-05-28
- **Summary:** Hold historical documents that are no longer the current source of truth, preserved for reference only.
- **Key sections:** Purpose, Convention, When to archive, Current source of truth, Related docs
- **Use this file for:** documentation index or thematic guide for architecture, testing, examples, or agents

### [docs/agents/README.md](docs/agents/README.md)
- **Title:** docs/agents
- **Audience:** AI agents and humans supervising agent-driven changes
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the guidance programming agents need to extend or modify the framework safely.
- **Key sections:** Purpose, Start here, What lives here, Cross-cutting rules (all agents must follow), Rule, Related docs, …
- **Use this file for:** documentation index or thematic guide for architecture, testing, examples, or agents

### [docs/agents/checklists/README.md](docs/agents/checklists/README.md)
- **Title:** docs/agents/checklists
- **Audience:** AI agents and humans supervising automated work
- **Last reviewed:** 2026-05-28
- **Summary:** This directory stores machine-readable and human-readable checklists that guide safe changes across the repository.
- **Key sections:** Purpose, Typical checklist types, Current checklists, Usage rule, Related docs
- **Use this file for:** documentation index or thematic guide for architecture, testing, examples, or agents

### [docs/agents/examples/README.md](docs/agents/examples/README.md)
- **Title:** docs/agents/examples
- **Audience:** AI agents and humans
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains example prompts and examples that show future agents how the framework is expected to be extended.
- **Key sections:** Purpose, Typical contents, Rule, Related docs
- **Use this file for:** documentation index or thematic guide for architecture, testing, examples, or agents

### [docs/architecture/README.md](docs/architecture/README.md)
- **Title:** docs/architecture
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the architecture source-of-truth documents for the public framework.
- **Key sections:** Purpose, Key documents, How to use this directory, Related docs, Current milestone
- **Use this file for:** documentation index or thematic guide for architecture, testing, examples, or agents

### [docs/development/README.md](docs/development/README.md)
- **Title:** docs/development
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains development-focused documentation: guides, references, and setup instructions for contributors working on the framework.
- **Key sections:** Purpose, Current contents, Which docs are current vs historical, Related docs
- **Use this file for:** documentation index or thematic guide for architecture, testing, examples, or agents

### [docs/examples/README.md](docs/examples/README.md)
- **Title:** docs/examples
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains narrative documentation for major public example domains and extension scenarios. It explains **what the examples demonstrate** and **how they relate to the framework's composition and extension model**.
- **Key sections:** Purpose, What counts as an example, Flagship examples, Phase 1 flagship workflow, Related docs
- **Use this file for:** documentation index or thematic guide for architecture, testing, examples, or agents

### [docs/history/README.md](docs/history/README.md)
- **Title:** Historical Documentation
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory preserves historical milestone artifacts from completed phases. These documents are retained for audit and reference purposes but are **not** authoritative for current project status.
- **Key sections:** Purpose, Contents, Current status, See also
- **Use this file for:** documentation index or thematic guide for architecture, testing, examples, or agents

### [docs/implementation/README.md](docs/implementation/README.md)
- **Title:** docs/implementation
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains implementation-level documents: plans, validation reports, and technical guides produced during specific development milestones.
- **Key sections:** Purpose, Important: some files are milestone-specific, Current contents, Archive convention, Current source of truth, Related docs
- **Use this file for:** documentation index or thematic guide for architecture, testing, examples, or agents

### [docs/mcp/README.md](docs/mcp/README.md)
- **Title:** MCP Documentation
- **Audience:** developers, integrators, AI agents
- **Last reviewed:** 2026-11-23
- **Summary:** This directory documents the Model Context Protocol (MCP) surface exposed by the dibaso framework through `apps/mcp_server`.
- **Key sections:** Purpose, Contents, Quick reference, Machine-readable catalog, Related docs
- **Use this file for:** documentation index or thematic guide for architecture, testing, examples, or agents

### [docs/testing/README.md](docs/testing/README.md)
- **Title:** docs/testing
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory documents the testing philosophy and test harness patterns of the framework.
- **Key sections:** Purpose, Focus areas, Related docs, Milestone status
- **Use this file for:** documentation index or thematic guide for architecture, testing, examples, or agents

## Tests

### [tests/README.md](tests/README.md)
- **Title:** Top-level tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Top-level test layout for the public framework. Tests are organized into a three-tier pyramid.
- **Key sections:** Purpose, Testing pyramid, Running tests, Phase sign-off relevance, Rules, Related docs, …
- **Use this file for:** test-scope guide describing what this test area covers

### [tests/fixtures/extensions/bad_destructive_migration/README.md](tests/fixtures/extensions/bad_destructive_migration/README.md)
- **Title:** Bad Destructive Migration Fixture
- **Audience:** ⚠ missing
- **Last reviewed:** ⚠ missing
- **Summary:** This fixture is intentionally unsafe. It is schema-valid so approval-denial tests can exercise the real extension approval path, but its migration attempts to drop `platform.tenant` and must be denied by deterministic admission before any human approval task is reachable.
- **Purpose section:** ⚠ missing
- **Use this file for:** test-scope guide describing what this test area covers

### [tests/integration/README.md](tests/integration/README.md)
- **Title:** Integration tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Integration tests that exercise APIs, DB flows, migrations, and service interactions in a controlled environment. These tests validate that components work correctly together and are critical for Phase 1 sign-off.
- **Key sections:** Purpose, What belongs here, Running, Milestone status, Rules, See also
- **Use this file for:** test-scope guide describing what this test area covers

### [tests/load/README.md](tests/load/README.md)
- **Title:** Load tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Load, stress, and resilience validation for the framework. This area is currently scaffolding-heavy — it should grow as Phase 1 sign-off approaches.
- **Key sections:** Purpose, What belongs here, Current maturity, Running, Phase 1 sign-off relevance, Rules, …
- **Use this file for:** test-scope guide describing what this test area covers

### [tests/unit/README.md](tests/unit/README.md)
- **Title:** Unit tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Fast, isolated tests for pure functions, metadata merging, formatting, planning logic, and other deterministic behavior. Unit tests form the base of the testing pyramid and should run in seconds with no external dependencies.
- **Key sections:** Purpose, What belongs here, Running, Rules, See also
- **Use this file for:** test-scope guide describing what this test area covers

## Crates

### [crates/README.md](crates/README.md)
- **Title:** Rust workspace
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the Rust workspace used for framework hot paths and Python bindings.
- **Key sections:** Purpose, Structure, Shipped Rust modules (PyO3 surface), Current phase relevance, Design rule, Building, …
- **Use this file for:** Rust workspace/crate guide for low-level performance or bindings components

### [crates/dibaso_rust_core/README.md](crates/dibaso_rust_core/README.md)
- **Title:** dibaso_rust_core
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_rust_core` holds pure Rust implementations for performance-sensitive or low-level framework functionality.
- **Key sections:** Purpose, Responsibilities, Rules, Related docs
- **Use this file for:** Rust workspace/crate guide for low-level performance or bindings components

## Docker

### [docker/python/README.md](docker/python/README.md)
- **Title:** docker/python
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains Python-runtime Docker build assets for the framework, including the optional free-threaded build path.
- **Key sections:** Purpose, Contents, When to use, Related docs
- **Use this file for:** runtime/build environment documentation

## Compose

### [compose/README.md](compose/README.md)
- **Title:** Local compose stack
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** The compose stack defines the complete local development environment. Services are organized into a **basic** (default) profile and a **full** profile.
- **Key sections:** Purpose, Validate first, Host prerequisites (even with Docker), Docker daemon socket and rootless setups, Building images on IPv6-only / restricted-DNS hosts, Profiles and modes, …
- **Use this file for:** local deployment instructions for the multi-service stack

## Scripts

### [scripts/README.md](scripts/README.md)
- **Title:** scripts
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains operational helper scripts for local development, release packaging, artifact verification, lockfile checks, and convenience tooling.
- **Key sections:** Purpose, Important scripts, CI usage, Required preflight, Rule, Related docs
- **Use this file for:** utility script index and usage guide

### [scripts/skill_extractor/README.md](scripts/skill_extractor/README.md)
- **Title:** Skill Extractor Swarm
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Governed repository-analysis pipeline that extracts machine-readable agent skills (tools) from the dibaso-core codebase. Every extracted capability carries **implementation status**, **phase status**, **scope classification**, and **confidence** metadata — ensuring no hallucinated, stale, or unsafe tools are emitted.
- **Key sections:** Purpose, Architecture, Multi-catalog output, Quick start, CLI options, Examples, …
- **Use this file for:** utility script index and usage guide

## Wasm

### [wasm/README.md](wasm/README.md)
- **Title:** wasm
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory is the public placeholder for future **Wasm Skills runtime** work (Phase 4 of the roadmap).
- **Key sections:** Purpose, Current status, Planned scope (Phase 4), Related docs
- **Use this file for:** Wasm/skills design-space documentation

## Other

### [.claude/worktrees/agent-a2fe4e06e95ef1503/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/README.md)
- **Title:** dibaso-core (Apache 2.0)
- **Audience:** Contributors, integrators, AI agents | **Last reviewed:** 2026-05-29
- **Last reviewed:** 2026-05-29
- **Summary:** dibaso-core is an open framework for building deterministic, agent-ready business applications. It provides metadata-driven UI, MCP-native tool surfaces, governed extension composition, and a fully self-hostable stack — so teams can ship business software that is safe to extend, safe for AI, and safe to run on-prem.
- **Key sections:** North Star, Try it, Run And Test Locally, Purpose, Why this exists, What makes it different, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/apps/agent_api/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/apps/agent_api/README.md)
- **Title:** agent_api
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `agent_api` hosts the public orchestration examples and safe AI-facing flows for the framework. It demonstrates how prompts become plans, previews, HITL states, and deterministic follow-up actions.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Demo endpoints, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/apps/agent_api/alembic/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/apps/agent_api/alembic/README.md)
- **Title:** agent_api Alembic migrations
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds the **service-owned Alembic migration stream** for `agent_api`.
- **Key sections:** Purpose, Rules, Typical commands, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/apps/core_api/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/apps/core_api/README.md)
- **Title:** core_api
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `core_api` is the deterministic backend surface for the public framework. It owns framework-level APIs, service-owned migrations, UI metadata/data endpoints, extension composition endpoints, and session bootstrap primitives.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Depends on, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/apps/core_api/alembic/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/apps/core_api/alembic/README.md)
- **Title:** core_api Alembic migrations
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds the **service-owned Alembic migration stream** for `core_api`.
- **Key sections:** Purpose, Migration layout, Rules, Typical commands, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/apps/edge_gateway/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/apps/edge_gateway/README.md)
- **Title:** edge_gateway
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `edge_gateway` is a **scaffold/placeholder** for the public edge/robotics integration surface. It is intended to demonstrate how an on-prem edge service would fit into the framework without putting proprietary adapters in the public repo.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Depends on, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/apps/enterprise_core_gateway/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/apps/enterprise_core_gateway/README.md)
- **Title:** enterprise_core_gateway
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `enterprise_core_gateway` is an **optional infrastructure-layer proxy/facade** for the external **ORPRA.AI Enterprise Core** RAG service. It delegates all operations to `EnterpriseCoreClient` — it does not implement any RAG logic itself.
- **Key sections:** Purpose, When to deploy the gateway, Routing model, Responsibilities, What this component does NOT own, Local usage, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/apps/enterprise_core_gateway/alembic/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/apps/enterprise_core_gateway/alembic/README.md)
- **Title:** enterprise_core_gateway Alembic migrations
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds the **service-owned Alembic migration stream** for `enterprise_core_gateway`.
- **Key sections:** Purpose, Rules, Typical commands, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/apps/job_worker/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/apps/job_worker/README.md)
- **Title:** job_worker
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `job_worker` is a **scaffold** for the framework-side background execution surface. It is the right place for scheduled jobs, long-running tasks, and maintenance work that should not run on synchronous API request paths.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Job contract, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/apps/mcp_server/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/apps/mcp_server/README.md)
- **Title:** mcp_server
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-11-23
- **Summary:** `mcp_server` exposes a Model Context Protocol (MCP) surface on top of dibaso backend capabilities so external AI tools and IDEs can talk to the framework through a standard interface.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Registered tools, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/apps/mocks/enterprise_core_mock/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/apps/mocks/enterprise_core_mock/README.md)
- **Title:** enterprise_core_mock
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Contract-compliant mock of the external **ORPRA.AI Enterprise Core** RAG service. This mock simulates the Enterprise Core API for local development and CI testing, returning deterministic responses that match the public contract DTOs.
- **Key sections:** Purpose, Classification, What this is, Endpoints, Error modes, Port, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/apps/ui_shell/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/apps/ui_shell/README.md)
- **Title:** ui_shell
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `ui_shell` is the public SvelteKit application shell that demonstrates the metadata-driven list/card UI model, omnibar behavior, session bootstrap, and dynamic routes for dibaso.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Collaboration UI components, Workflow UI pages, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/apps/ui_shell/tests/e2e/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/apps/ui_shell/tests/e2e/README.md)
- **Title:** UI end-to-end tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Playwright-based end-to-end coverage for the SvelteKit UI shell.
- **Key sections:** Purpose, What belongs here, Rules, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/compose/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/compose/README.md)
- **Title:** Local compose stack
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** The compose stack defines the complete local development environment. Services are organized into a **basic** (default) profile and a **full** profile.
- **Key sections:** Purpose, Validate first, Host prerequisites (even with Docker), Docker daemon socket and rootless setups, Building images on IPv6-only / restricted-DNS hosts, Profiles and modes, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/crates/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/crates/README.md)
- **Title:** Rust workspace
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the Rust workspace used for framework hot paths and Python bindings.
- **Key sections:** Purpose, Structure, Shipped Rust modules (PyO3 surface), Current phase relevance, Design rule, Building, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/crates/dibaso_rust_core/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/crates/dibaso_rust_core/README.md)
- **Title:** dibaso_rust_core
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_rust_core` holds pure Rust implementations for performance-sensitive or low-level framework functionality.
- **Key sections:** Purpose, Responsibilities, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/docker/python/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/docker/python/README.md)
- **Title:** docker/python
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains Python-runtime Docker build assets for the framework, including the optional free-threaded build path.
- **Key sections:** Purpose, Contents, When to use, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/docs/_archive/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/docs/_archive/README.md)
- **Title:** docs/_archive
- **Audience:** Contributors, maintainers, AI agents | **Last reviewed:** 2026-05-28
- **Last reviewed:** 2026-05-28
- **Summary:** Hold historical documents that are no longer the current source of truth, preserved for reference only.
- **Key sections:** Purpose, Convention, When to archive, Current source of truth, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/docs/agents/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/docs/agents/README.md)
- **Title:** docs/agents
- **Audience:** AI agents and humans supervising agent-driven changes
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the guidance programming agents need to extend or modify the framework safely.
- **Key sections:** Purpose, Start here, What lives here, Cross-cutting rules (all agents must follow), Rule, Related docs, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/docs/agents/checklists/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/docs/agents/checklists/README.md)
- **Title:** docs/agents/checklists
- **Audience:** AI agents and humans supervising automated work
- **Last reviewed:** 2026-05-28
- **Summary:** This directory stores machine-readable and human-readable checklists that guide safe changes across the repository.
- **Key sections:** Purpose, Typical checklist types, Current checklists, Usage rule, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/docs/agents/examples/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/docs/agents/examples/README.md)
- **Title:** docs/agents/examples
- **Audience:** AI agents and humans
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains example prompts and examples that show future agents how the framework is expected to be extended.
- **Key sections:** Purpose, Typical contents, Rule, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/docs/architecture/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/docs/architecture/README.md)
- **Title:** docs/architecture
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the architecture source-of-truth documents for the public framework.
- **Key sections:** Purpose, Key documents, How to use this directory, Related docs, Current milestone
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/docs/development/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/docs/development/README.md)
- **Title:** docs/development
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains development-focused documentation: guides, references, and setup instructions for contributors working on the framework.
- **Key sections:** Purpose, Current contents, Which docs are current vs historical, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/docs/examples/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/docs/examples/README.md)
- **Title:** docs/examples
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains narrative documentation for major public example domains and extension scenarios. It explains **what the examples demonstrate** and **how they relate to the framework's composition and extension model**.
- **Key sections:** Purpose, What counts as an example, Flagship examples, Phase 1 flagship workflow, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/docs/history/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/docs/history/README.md)
- **Title:** Historical Documentation
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory preserves historical milestone artifacts from completed phases. These documents are retained for audit and reference purposes but are **not** authoritative for current project status.
- **Key sections:** Purpose, Contents, Current status, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/docs/implementation/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/docs/implementation/README.md)
- **Title:** docs/implementation
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains implementation-level documents: plans, validation reports, and technical guides produced during specific development milestones.
- **Key sections:** Purpose, Important: some files are milestone-specific, Current contents, Archive convention, Current source of truth, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/docs/mcp/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/docs/mcp/README.md)
- **Title:** MCP Documentation
- **Audience:** developers, integrators, AI agents
- **Last reviewed:** 2026-11-23
- **Summary:** This directory documents the Model Context Protocol (MCP) surface exposed by the dibaso framework through `apps/mcp_server`.
- **Key sections:** Purpose, Contents, Quick reference, Machine-readable catalog, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/docs/testing/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/docs/testing/README.md)
- **Title:** docs/testing
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory documents the testing philosophy and test harness patterns of the framework.
- **Key sections:** Purpose, Focus areas, Related docs, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_bundle_extension/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_bundle_extension/README.md)
- **Title:** Customer bundle extension example
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains a bundle-style example showing how multiple customer-facing extensions can be composed together into a single deployable unit. Use this example to understand: - extension bundle shape and manifest structure
- **Key sections:** Purpose, What's included, Relationship to customer_master_data_pack, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_linkedin_extension/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_linkedin_extension/README.md)
- **Title:** Customer LinkedIn Profile Extension
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This extension adds a structured `linkedin_profile_url` field to customer contacts. It demonstrates: - a field extension with validation semantics
- **Key sections:** Purpose, Why this example exists, Related docs, Related folders
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_linkedin_extension/deployment/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_linkedin_extension/deployment/README.md)
- **Title:** customer_linkedin_extension/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **deployment artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_linkedin_extension/mcp/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_linkedin_extension/mcp/README.md)
- **Title:** customer_linkedin_extension/mcp
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **mcp artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_linkedin_extension/metadata/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_linkedin_extension/metadata/README.md)
- **Title:** customer_linkedin_extension/metadata
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **metadata artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_linkedin_extension/related_extensions/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_linkedin_extension/related_extensions/README.md)
- **Title:** customer_linkedin_extension/related_extensions
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **related_extensions artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_linkedin_extension/sql/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_linkedin_extension/sql/README.md)
- **Title:** customer_linkedin_extension/sql
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **sql artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_linkedin_extension/tests/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_linkedin_extension/tests/README.md)
- **Title:** customer_linkedin_extension/tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **tests artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_linkedin_extension/ui/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_linkedin_extension/ui/README.md)
- **Title:** customer_linkedin_extension/ui
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **ui artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_master_data_pack/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_master_data_pack/README.md)
- **Title:** customer-master-data-pack
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** A curated built-in bundle that composes the public master-data extensions shipped with the framework: - `customer-notes` - `customer-linkedin-profile`
- **Key sections:** Purpose, Intended usage, Activation notes, Documentation note, Contents, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_master_data_pack/deployment/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_master_data_pack/deployment/README.md)
- **Title:** customer_master_data_pack/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **deployment artifacts** for the `customer_master_data_pack` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_master_data_pack/seed/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_master_data_pack/seed/README.md)
- **Title:** Seed data for customer master data stewardship
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Deterministic seed data used by integration tests and demos of the flagship Customer Master Data Stewardship workflow.
- **Key sections:** Purpose, Contents, Ambiguity outcomes covered, Usage, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_master_data_stewardship/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_master_data_stewardship/README.md)
- **Title:** Customer Master Data Stewardship — Flagship Workflow
- **Audience:** Contributors, integrators, AI agents | **Last reviewed:** 2026-05-28
- **Last reviewed:** 2026-05-28
- **Summary:** This is the **primary public flagship workflow** for the dibaso-core framework. It exercises the full stack end-to-end — deterministic APIs, metadata-driven UI, MCP tools, agent routing, HITL ambiguity handling, evidence, and extensions — through a single coherent customer master-data stewardship story.
- **Key sections:** Purpose, What this directory contains, Why this is the flagship workflow, Quick start, Entry points, Ambiguity scenarios in seed data, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_notes_extension/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_notes_extension/README.md)
- **Title:** Customer Notes Extension Example
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This example shows how **dibaso-core** handles a natural-language schema change request safely: The example demonstrates five generated artifacts: 1. metadata patches
- **Key sections:** Purpose, Alembic migration, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_notes_extension/deployment/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_notes_extension/deployment/README.md)
- **Title:** customer_notes_extension/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **deployment artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_notes_extension/mcp/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_notes_extension/mcp/README.md)
- **Title:** customer_notes_extension/mcp
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **mcp artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_notes_extension/metadata/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_notes_extension/metadata/README.md)
- **Title:** customer_notes_extension/metadata
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **metadata artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_notes_extension/related_extensions/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_notes_extension/related_extensions/README.md)
- **Title:** customer_notes_extension/related_extensions
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **related_extensions artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_notes_extension/sql/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_notes_extension/sql/README.md)
- **Title:** customer_notes_extension/sql
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **sql artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_notes_extension/tests/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_notes_extension/tests/README.md)
- **Title:** customer_notes_extension/tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **tests artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_notes_extension/ui/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_notes_extension/ui/README.md)
- **Title:** customer_notes_extension/ui
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **ui artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_vendor_bank_accounts_extension/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_vendor_bank_accounts_extension/README.md)
- **Title:** Customer & Vendor Bank Accounts Extension
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This extension adds a **master-data aggregate** for bank accounts to the Universal Party Model. It supports: - multiple bank accounts per party
- **Key sections:** Purpose, Security posture, Delivery posture, Notes for contributors, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_vendor_bank_accounts_extension/deployment/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_vendor_bank_accounts_extension/deployment/README.md)
- **Title:** customer_vendor_bank_accounts_extension/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **deployment artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_vendor_bank_accounts_extension/mcp/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_vendor_bank_accounts_extension/mcp/README.md)
- **Title:** customer_vendor_bank_accounts_extension/mcp
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **mcp artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_vendor_bank_accounts_extension/metadata/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_vendor_bank_accounts_extension/metadata/README.md)
- **Title:** customer_vendor_bank_accounts_extension/metadata
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **metadata artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_vendor_bank_accounts_extension/security/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_vendor_bank_accounts_extension/security/README.md)
- **Title:** customer_vendor_bank_accounts_extension/security
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **security artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_vendor_bank_accounts_extension/sql/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_vendor_bank_accounts_extension/sql/README.md)
- **Title:** customer_vendor_bank_accounts_extension/sql
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **sql artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_vendor_bank_accounts_extension/tests/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_vendor_bank_accounts_extension/tests/README.md)
- **Title:** customer_vendor_bank_accounts_extension/tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **tests artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_vendor_bank_accounts_extension/ui/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/customer_vendor_bank_accounts_extension/ui/README.md)
- **Title:** customer_vendor_bank_accounts_extension/ui
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **ui artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/workflows/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/workflows/README.md)
- **Title:** Workflow Examples
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Sample workflow definitions for the `dibaso_workflows` DSL. Each YAML file is valid against `WorkflowDefinitionDSL` and can be used as a starting point for your own workflows.
- **Purpose section:** ⚠ missing
- **Key sections:** Catalog, Validate a definition, Run a definition end-to-end (in-process), Test timer / retry behavior in microseconds, Replaying an existing run, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/infra/ai/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/infra/ai/README.md)
- **Title:** infra/ai
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds AI-related infrastructure configuration files for local and on-prem development — primarily model registry definitions used by the AI runtime layer.
- **Key sections:** Purpose, Contents, Configured providers, Current status, Relationship to AI runtime, Configuration precedence, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/infra/caddy/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/infra/caddy/README.md)
- **Title:** infra/caddy
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the Caddy reverse-proxy configuration and Dockerfile used for local HTTPS (dev-secure mode) in the compose stack.
- **Key sections:** Purpose, Contents, How local HTTPS / dev-secure mode uses these files, What not to edit casually, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/infra/garage/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/infra/garage/README.md)
- **Title:** infra/garage
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Garage (S3-compatible object storage) configuration for local and on-prem development. Garage serves as the framework's object-storage abstraction layer for artifacts, evidence, and reports.
- **Key sections:** Purpose, Key files, Role in framework, Current maturity, Runtime defaults (local compose), Automatic bootstrap in compose, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/infra/grafana/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/infra/grafana/README.md)
- **Title:** infra/grafana
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains Grafana dashboard definitions for the framework's local observability stack.
- **Key sections:** Purpose, Contents, How dashboards are provisioned, Relationship to observability plan, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/infra/keycloak/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/infra/keycloak/README.md)
- **Title:** infra/keycloak
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Reference Keycloak realm/bootstrap assets for local and on-prem development. This directory provides the identity provider configuration used by the compose stack.
- **Key sections:** Purpose, Key files, Realm export purpose, Local dev assumptions, Security warnings, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/infra/otel/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/infra/otel/README.md)
- **Title:** infra/otel
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** OpenTelemetry Collector configuration and observability-stack integration for local/on-prem development. The OTEL Collector is the central telemetry pipeline for the framework.
- **Key sections:** Purpose, Key files, OTEL Collector role, Trace / metric / log expectations, Validation, Safety rules, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/infra/postgres/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/infra/postgres/README.md)
- **Title:** infra/postgres
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory defines the framework-side PostgreSQL integration boundaries: - bootstrap SQL for the local stack - base schema guidance
- **Key sections:** Purpose, Important subdirectory, Design rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/infra/postgres/initdb/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/infra/postgres/initdb/README.md)
- **Title:** infra/postgres/initdb
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Bootstrap SQL files for local development and framework-owned base schema setup.
- **Key sections:** Purpose, Key files, Usage notes, Safety rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/infra/prometheus/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/infra/prometheus/README.md)
- **Title:** infra/prometheus
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains Prometheus scrape configuration and alert rules for local development and observability validation.
- **Key sections:** Purpose, Contents, Scrape config, Alert rules, How to validate locally, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_address/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_address/README.md)
- **Title:** dibaso_address
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-12-08
- **Summary:** Resolves postal addresses to official reference ids: country providers, sources, import and a deterministic resolver. - **Street key** (`street.py`): `split_street_line` and the language-neutral `street_key`
- **Key sections:** Purpose, Configuration, Data and attribution, Dependencies, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_ai_runtime/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_ai_runtime/README.md)
- **Title:** dibaso_ai_runtime
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_ai_runtime` is the shared AI-provider runtime layer for the public framework. It provides: - provider abstraction
- **Key sections:** Purpose, Responsibilities, What this package does not do, Related docs, Testing, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_collaboration/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_collaboration/README.md)
- **Title:** dibaso_collaboration
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_collaboration` is the shared collaboration library for the Collaboration Foundation. It contains contracts, domain models, repository functions, authorization helpers, event wrappers, and service orchestration — consumed by `core_api` routes and `job_worker` jobs.
- **Key sections:** Purpose, Responsibilities, Key modules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_common/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_common/README.md)
- **Title:** dibaso_common
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_common` is the shared Python infrastructure library for the public framework.
- **Key sections:** Purpose, Responsibilities, Important sub-areas, Example, Related docs, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_common/src/dibaso_common/observability/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_common/src/dibaso_common/observability/README.md)
- **Title:** dibaso_common.observability
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This package contains the shared observability substrate used by dibaso backend services.
- **Key sections:** Purpose, Responsibilities, Design rule, Related docs, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_composition/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_composition/README.md)
- **Title:** dibaso_composition
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_composition` implements the **Core Composition Framework (CCF)** for the public repo.
- **Key sections:** Purpose, Responsibilities, Current scope, Key modules, Related docs, Event envelope integration
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_enterprise_core_client/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_enterprise_core_client/README.md)
- **Title:** dibaso_enterprise_core_client
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Canonical typed client for the **Enterprise Core** external service boundary. Applications use this client directly to communicate with the Enterprise Core RAG service — the `DIBASO_ENTERPRISE_CORE_BASE_URL` environment variable determines the target (real service,
- **Key sections:** Purpose, Classification, Routing model, Resilience, Usage, Related docs, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_enterprise_core_contracts/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_enterprise_core_contracts/README.md)
- **Title:** dibaso_enterprise_core_contracts
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Public typed contracts (Pydantic models) for the **Enterprise Core** external service boundary. These models define the data shapes exchanged between dibaso-core applications and the external ORPRA.AI Enterprise Core RAG service.
- **Key sections:** Purpose, Classification, What lives here, What does NOT live here, Usage, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_examples/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_examples/README.md)
- **Title:** dibaso_examples
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_examples` contains public, runnable example logic used to demonstrate how the framework is meant to be extended and consumed. This library is the **runtime home** for example domains — it provides the actual routers, metadata, and endpoints that power the example scenarios.
- **Key sections:** Purpose, Responsibilities, Typical contents, Public flagship workflow, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_query_catalog/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_query_catalog/README.md)
- **Title:** dibaso_query_catalog
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This library implements the core query catalog pipeline: - **Compiler** (`compiler.py`): Turns `QuerySpec` definitions into compiled `QueryContract` entries stored in `platform.query_catalog`. - **Repository** (`repository.py`): Async CRUD for `platform.query_catalog` and `platform.query_catalog_audit`.
- **Key sections:** Purpose, Dependencies, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_query_contracts/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_query_contracts/README.md)
- **Title:** dibaso_query_contracts
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This library defines the shared data contracts used across the query catalog pipeline: - **Enumerations**: `QueryClass`, `ProjectionMode`, `OwnerKind`, `BundleMode`, `FieldClassification`, `VisibilityScope`, `MaskingPolicy` - **Catalog entries**: `ColumnCatalogEntry`, `RelationshipCatalogEntry`
- **Key sections:** Purpose, Usage, Dependencies, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_query_introspection/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_query_introspection/README.md)
- **Title:** dibaso_query_introspection
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This library scans metadata sources and produces `ColumnCatalogEntry` and `RelationshipCatalogEntry` objects: - **sqlalchemy_scan** (`sqlalchemy_scan.py`): Scans SQLAlchemy `MetaData` objects (framework + example), reads `Column.info` dicts, emits catalog entries. - **extension_scan** (`extension_scan.py`): Scans CCF extension snapshots for extension-owned columns and relationships.
- **Key sections:** Purpose, Dependencies, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_rust_bindings/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_rust_bindings/README.md)
- **Title:** dibaso_rust_bindings
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_rust_bindings` is the Python-facing binding layer for Rust code used by the framework.
- **Key sections:** Purpose, Responsibilities, Rules, Exposed surface (current), Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_testkit/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_testkit/README.md)
- **Title:** dibaso_testkit
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_testkit` provides testing helpers for isolated, deterministic integration and system tests.
- **Key sections:** Purpose, Responsibilities, Example uses, Related docs, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_ui_runtime/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_ui_runtime/README.md)
- **Title:** dibaso_ui_runtime
- **Audience:** ⚠ missing
- **Last reviewed:** ⚠ missing
- **Summary:** Framework-level generic entity UI runtime for the dibaso platform.
- **Purpose section:** ⚠ missing
- **Key sections:** Status, Public surface, Generic delete routes
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_workflows/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_workflows/README.md)
- **Title:** dibaso_workflows
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** production-ready native track (N0–N6, N9, N10 complete — see `_devel/130_native_vs_temporal.yaml`)
- **Purpose section:** ⚠ missing
- **Key sections:** TL;DR, Why another workflow engine?, Architecture at a glance, Module map, The deterministic zone (and why it matters), Status, outcome, and i18n — one source of truth, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/packages/dibaso-chat/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/packages/dibaso-chat/README.md)
- **Title:** @dibaso/chat
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Omnibar, chat-shell, and related UI primitives for dibaso.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/packages/dibaso-formatting/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/packages/dibaso-formatting/README.md)
- **Title:** @dibaso/formatting
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Safe formatting and presentation-rule helpers for list/card rendering.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/packages/dibaso-grid/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/packages/dibaso-grid/README.md)
- **Title:** @dibaso/grid
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Thin internal Svelte wrapper around AG Grid JavaScript core for list-heavy business views.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/packages/dibaso-ui-contracts/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/packages/dibaso-ui-contracts/README.md)
- **Title:** @dibaso/ui-contracts
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Shared frontend TypeScript/Zod contracts for entity schemas, list/card view metadata, omnibar results, formatting rules, and personalization state.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/packages/dibaso-ui-renderer/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/packages/dibaso-ui-renderer/README.md)
- **Title:** @dibaso/ui-renderer
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Metadata-driven card/detail rendering primitives for the dibaso UI shell.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/scripts/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/scripts/README.md)
- **Title:** scripts
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains operational helper scripts for local development, release packaging, artifact verification, lockfile checks, and convenience tooling.
- **Key sections:** Purpose, Important scripts, CI usage, Required preflight, Rule, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/scripts/skill_extractor/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/scripts/skill_extractor/README.md)
- **Title:** Skill Extractor Swarm
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Governed repository-analysis pipeline that extracts machine-readable agent skills (tools) from the dibaso-core codebase. Every extracted capability carries **implementation status**, **phase status**, **scope classification**, and **confidence** metadata — ensuring no hallucinated, stale, or unsafe tools are emitted.
- **Key sections:** Purpose, Architecture, Multi-catalog output, Quick start, CLI options, Examples, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/tests/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/tests/README.md)
- **Title:** Top-level tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Top-level test layout for the public framework. Tests are organized into a three-tier pyramid.
- **Key sections:** Purpose, Testing pyramid, Running tests, Phase sign-off relevance, Rules, Related docs, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/tests/fixtures/extensions/bad_destructive_migration/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/tests/fixtures/extensions/bad_destructive_migration/README.md)
- **Title:** Bad Destructive Migration Fixture
- **Audience:** ⚠ missing
- **Last reviewed:** ⚠ missing
- **Summary:** This fixture is intentionally unsafe. It is schema-valid so approval-denial tests can exercise the real extension approval path, but its migration attempts to drop `platform.tenant` and must be denied by deterministic admission before any human approval task is reachable.
- **Purpose section:** ⚠ missing
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/tests/integration/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/tests/integration/README.md)
- **Title:** Integration tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Integration tests that exercise APIs, DB flows, migrations, and service interactions in a controlled environment. These tests validate that components work correctly together and are critical for Phase 1 sign-off.
- **Key sections:** Purpose, What belongs here, Running, Milestone status, Rules, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/tests/load/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/tests/load/README.md)
- **Title:** Load tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Load, stress, and resilience validation for the framework. This area is currently scaffolding-heavy — it should grow as Phase 1 sign-off approaches.
- **Key sections:** Purpose, What belongs here, Current maturity, Running, Phase 1 sign-off relevance, Rules, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/tests/unit/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/tests/unit/README.md)
- **Title:** Unit tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Fast, isolated tests for pure functions, metadata merging, formatting, planning logic, and other deterministic behavior. Unit tests form the base of the testing pyramid and should run in seconds with no external dependencies.
- **Key sections:** Purpose, What belongs here, Running, Rules, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/wasm/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/wasm/README.md)
- **Title:** wasm
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory is the public placeholder for future **Wasm Skills runtime** work (Phase 4 of the roadmap).
- **Key sections:** Purpose, Current status, Planned scope (Phase 4), Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/README.md)
- **Title:** dibaso-core (Apache 2.0)
- **Audience:** Contributors, integrators, AI agents | **Last reviewed:** 2026-05-29
- **Last reviewed:** 2026-05-29
- **Summary:** dibaso-core is an open framework for building deterministic, agent-ready business applications. It provides metadata-driven UI, MCP-native tool surfaces, governed extension composition, and a fully self-hostable stack — so teams can ship business software that is safe to extend, safe for AI, and safe to run on-prem.
- **Key sections:** North Star, Try it, Run And Test Locally, Purpose, Why this exists, What makes it different, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/apps/agent_api/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/apps/agent_api/README.md)
- **Title:** agent_api
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `agent_api` hosts the public orchestration examples and safe AI-facing flows for the framework. It demonstrates how prompts become plans, previews, HITL states, and deterministic follow-up actions.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Demo endpoints, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/apps/agent_api/alembic/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/apps/agent_api/alembic/README.md)
- **Title:** agent_api Alembic migrations
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds the **service-owned Alembic migration stream** for `agent_api`.
- **Key sections:** Purpose, Rules, Typical commands, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/apps/core_api/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/apps/core_api/README.md)
- **Title:** core_api
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `core_api` is the deterministic backend surface for the public framework. It owns framework-level APIs, service-owned migrations, UI metadata/data endpoints, extension composition endpoints, and session bootstrap primitives.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Depends on, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/apps/core_api/alembic/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/apps/core_api/alembic/README.md)
- **Title:** core_api Alembic migrations
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds the **service-owned Alembic migration stream** for `core_api`.
- **Key sections:** Purpose, Migration layout, Rules, Typical commands, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/apps/edge_gateway/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/apps/edge_gateway/README.md)
- **Title:** edge_gateway
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `edge_gateway` is a **scaffold/placeholder** for the public edge/robotics integration surface. It is intended to demonstrate how an on-prem edge service would fit into the framework without putting proprietary adapters in the public repo.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Depends on, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/apps/enterprise_core_gateway/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/apps/enterprise_core_gateway/README.md)
- **Title:** enterprise_core_gateway
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `enterprise_core_gateway` is an **optional infrastructure-layer proxy/facade** for the external **ORPRA.AI Enterprise Core** RAG service. It delegates all operations to `EnterpriseCoreClient` — it does not implement any RAG logic itself.
- **Key sections:** Purpose, When to deploy the gateway, Routing model, Responsibilities, What this component does NOT own, Local usage, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/apps/enterprise_core_gateway/alembic/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/apps/enterprise_core_gateway/alembic/README.md)
- **Title:** enterprise_core_gateway Alembic migrations
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds the **service-owned Alembic migration stream** for `enterprise_core_gateway`.
- **Key sections:** Purpose, Rules, Typical commands, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/apps/job_worker/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/apps/job_worker/README.md)
- **Title:** job_worker
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `job_worker` is a **scaffold** for the framework-side background execution surface. It is the right place for scheduled jobs, long-running tasks, and maintenance work that should not run on synchronous API request paths.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Job contract, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/apps/mcp_server/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/apps/mcp_server/README.md)
- **Title:** mcp_server
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-11-23
- **Summary:** `mcp_server` exposes a Model Context Protocol (MCP) surface on top of dibaso backend capabilities so external AI tools and IDEs can talk to the framework through a standard interface.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Registered tools, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/apps/mocks/enterprise_core_mock/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/apps/mocks/enterprise_core_mock/README.md)
- **Title:** enterprise_core_mock
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Contract-compliant mock of the external **ORPRA.AI Enterprise Core** RAG service. This mock simulates the Enterprise Core API for local development and CI testing, returning deterministic responses that match the public contract DTOs.
- **Key sections:** Purpose, Classification, What this is, Endpoints, Error modes, Port, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/apps/ui_shell/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/apps/ui_shell/README.md)
- **Title:** ui_shell
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `ui_shell` is the public SvelteKit application shell that demonstrates the metadata-driven list/card UI model, omnibar behavior, session bootstrap, and dynamic routes for dibaso.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Collaboration UI components, Workflow UI pages, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/apps/ui_shell/tests/e2e/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/apps/ui_shell/tests/e2e/README.md)
- **Title:** UI end-to-end tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Playwright-based end-to-end coverage for the SvelteKit UI shell.
- **Key sections:** Purpose, What belongs here, Rules, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/compose/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/compose/README.md)
- **Title:** Local compose stack
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** The compose stack defines the complete local development environment. Services are organized into a **basic** (default) profile and a **full** profile.
- **Key sections:** Purpose, Validate first, Host prerequisites (even with Docker), Docker daemon socket and rootless setups, Building images on IPv6-only / restricted-DNS hosts, Profiles and modes, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/crates/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/crates/README.md)
- **Title:** Rust workspace
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the Rust workspace used for framework hot paths and Python bindings.
- **Key sections:** Purpose, Structure, Shipped Rust modules (PyO3 surface), Current phase relevance, Design rule, Building, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/crates/dibaso_rust_core/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/crates/dibaso_rust_core/README.md)
- **Title:** dibaso_rust_core
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_rust_core` holds pure Rust implementations for performance-sensitive or low-level framework functionality.
- **Key sections:** Purpose, Responsibilities, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/docker/python/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/docker/python/README.md)
- **Title:** docker/python
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains Python-runtime Docker build assets for the framework, including the optional free-threaded build path.
- **Key sections:** Purpose, Contents, When to use, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/docs/_archive/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/docs/_archive/README.md)
- **Title:** docs/_archive
- **Audience:** Contributors, maintainers, AI agents | **Last reviewed:** 2026-05-28
- **Last reviewed:** 2026-05-28
- **Summary:** Hold historical documents that are no longer the current source of truth, preserved for reference only.
- **Key sections:** Purpose, Convention, When to archive, Current source of truth, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/docs/agents/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/docs/agents/README.md)
- **Title:** docs/agents
- **Audience:** AI agents and humans supervising agent-driven changes
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the guidance programming agents need to extend or modify the framework safely.
- **Key sections:** Purpose, Start here, What lives here, Cross-cutting rules (all agents must follow), Rule, Related docs, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/docs/agents/checklists/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/docs/agents/checklists/README.md)
- **Title:** docs/agents/checklists
- **Audience:** AI agents and humans supervising automated work
- **Last reviewed:** 2026-05-28
- **Summary:** This directory stores machine-readable and human-readable checklists that guide safe changes across the repository.
- **Key sections:** Purpose, Typical checklist types, Current checklists, Usage rule, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/docs/agents/examples/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/docs/agents/examples/README.md)
- **Title:** docs/agents/examples
- **Audience:** AI agents and humans
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains example prompts and examples that show future agents how the framework is expected to be extended.
- **Key sections:** Purpose, Typical contents, Rule, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/docs/architecture/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/docs/architecture/README.md)
- **Title:** docs/architecture
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the architecture source-of-truth documents for the public framework.
- **Key sections:** Purpose, Key documents, How to use this directory, Related docs, Current milestone
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/docs/development/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/docs/development/README.md)
- **Title:** docs/development
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains development-focused documentation: guides, references, and setup instructions for contributors working on the framework.
- **Key sections:** Purpose, Current contents, Which docs are current vs historical, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/docs/examples/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/docs/examples/README.md)
- **Title:** docs/examples
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains narrative documentation for major public example domains and extension scenarios. It explains **what the examples demonstrate** and **how they relate to the framework's composition and extension model**.
- **Key sections:** Purpose, What counts as an example, Flagship examples, Phase 1 flagship workflow, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/docs/history/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/docs/history/README.md)
- **Title:** Historical Documentation
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory preserves historical milestone artifacts from completed phases. These documents are retained for audit and reference purposes but are **not** authoritative for current project status.
- **Key sections:** Purpose, Contents, Current status, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/docs/implementation/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/docs/implementation/README.md)
- **Title:** docs/implementation
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains implementation-level documents: plans, validation reports, and technical guides produced during specific development milestones.
- **Key sections:** Purpose, Important: some files are milestone-specific, Current contents, Archive convention, Current source of truth, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/docs/mcp/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/docs/mcp/README.md)
- **Title:** MCP Documentation
- **Audience:** developers, integrators, AI agents
- **Last reviewed:** 2026-11-23
- **Summary:** This directory documents the Model Context Protocol (MCP) surface exposed by the dibaso framework through `apps/mcp_server`.
- **Key sections:** Purpose, Contents, Quick reference, Machine-readable catalog, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/docs/testing/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/docs/testing/README.md)
- **Title:** docs/testing
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory documents the testing philosophy and test harness patterns of the framework.
- **Key sections:** Purpose, Focus areas, Related docs, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_bundle_extension/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_bundle_extension/README.md)
- **Title:** Customer bundle extension example
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains a bundle-style example showing how multiple customer-facing extensions can be composed together into a single deployable unit. Use this example to understand: - extension bundle shape and manifest structure
- **Key sections:** Purpose, What's included, Relationship to customer_master_data_pack, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_linkedin_extension/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_linkedin_extension/README.md)
- **Title:** Customer LinkedIn Profile Extension
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This extension adds a structured `linkedin_profile_url` field to customer contacts. It demonstrates: - a field extension with validation semantics
- **Key sections:** Purpose, Why this example exists, Related docs, Related folders
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_linkedin_extension/deployment/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_linkedin_extension/deployment/README.md)
- **Title:** customer_linkedin_extension/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **deployment artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_linkedin_extension/mcp/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_linkedin_extension/mcp/README.md)
- **Title:** customer_linkedin_extension/mcp
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **mcp artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_linkedin_extension/metadata/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_linkedin_extension/metadata/README.md)
- **Title:** customer_linkedin_extension/metadata
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **metadata artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_linkedin_extension/related_extensions/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_linkedin_extension/related_extensions/README.md)
- **Title:** customer_linkedin_extension/related_extensions
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **related_extensions artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_linkedin_extension/sql/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_linkedin_extension/sql/README.md)
- **Title:** customer_linkedin_extension/sql
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **sql artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_linkedin_extension/tests/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_linkedin_extension/tests/README.md)
- **Title:** customer_linkedin_extension/tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **tests artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_linkedin_extension/ui/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_linkedin_extension/ui/README.md)
- **Title:** customer_linkedin_extension/ui
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **ui artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_master_data_pack/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_master_data_pack/README.md)
- **Title:** customer-master-data-pack
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** A curated built-in bundle that composes the public master-data extensions shipped with the framework: - `customer-notes` - `customer-linkedin-profile`
- **Key sections:** Purpose, Intended usage, Activation notes, Documentation note, Contents, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_master_data_pack/deployment/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_master_data_pack/deployment/README.md)
- **Title:** customer_master_data_pack/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **deployment artifacts** for the `customer_master_data_pack` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_master_data_pack/seed/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_master_data_pack/seed/README.md)
- **Title:** Seed data for customer master data stewardship
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Deterministic seed data used by integration tests and demos of the flagship Customer Master Data Stewardship workflow.
- **Key sections:** Purpose, Contents, Ambiguity outcomes covered, Usage, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_master_data_stewardship/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_master_data_stewardship/README.md)
- **Title:** Customer Master Data Stewardship — Flagship Workflow
- **Audience:** Contributors, integrators, AI agents | **Last reviewed:** 2026-05-28
- **Last reviewed:** 2026-05-28
- **Summary:** This is the **primary public flagship workflow** for the dibaso-core framework. It exercises the full stack end-to-end — deterministic APIs, metadata-driven UI, MCP tools, agent routing, HITL ambiguity handling, evidence, and extensions — through a single coherent customer master-data stewardship story.
- **Key sections:** Purpose, What this directory contains, Why this is the flagship workflow, Quick start, Entry points, Ambiguity scenarios in seed data, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_notes_extension/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_notes_extension/README.md)
- **Title:** Customer Notes Extension Example
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This example shows how **dibaso-core** handles a natural-language schema change request safely: The example demonstrates five generated artifacts: 1. metadata patches
- **Key sections:** Purpose, Alembic migration, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_notes_extension/deployment/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_notes_extension/deployment/README.md)
- **Title:** customer_notes_extension/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **deployment artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_notes_extension/mcp/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_notes_extension/mcp/README.md)
- **Title:** customer_notes_extension/mcp
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **mcp artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_notes_extension/metadata/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_notes_extension/metadata/README.md)
- **Title:** customer_notes_extension/metadata
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **metadata artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_notes_extension/related_extensions/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_notes_extension/related_extensions/README.md)
- **Title:** customer_notes_extension/related_extensions
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **related_extensions artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_notes_extension/sql/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_notes_extension/sql/README.md)
- **Title:** customer_notes_extension/sql
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **sql artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_notes_extension/tests/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_notes_extension/tests/README.md)
- **Title:** customer_notes_extension/tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **tests artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_notes_extension/ui/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_notes_extension/ui/README.md)
- **Title:** customer_notes_extension/ui
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **ui artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_vendor_bank_accounts_extension/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_vendor_bank_accounts_extension/README.md)
- **Title:** Customer & Vendor Bank Accounts Extension
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This extension adds a **master-data aggregate** for bank accounts to the Universal Party Model. It supports: - multiple bank accounts per party
- **Key sections:** Purpose, Security posture, Delivery posture, Notes for contributors, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_vendor_bank_accounts_extension/deployment/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_vendor_bank_accounts_extension/deployment/README.md)
- **Title:** customer_vendor_bank_accounts_extension/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **deployment artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_vendor_bank_accounts_extension/mcp/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_vendor_bank_accounts_extension/mcp/README.md)
- **Title:** customer_vendor_bank_accounts_extension/mcp
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **mcp artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_vendor_bank_accounts_extension/metadata/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_vendor_bank_accounts_extension/metadata/README.md)
- **Title:** customer_vendor_bank_accounts_extension/metadata
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **metadata artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_vendor_bank_accounts_extension/security/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_vendor_bank_accounts_extension/security/README.md)
- **Title:** customer_vendor_bank_accounts_extension/security
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **security artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_vendor_bank_accounts_extension/sql/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_vendor_bank_accounts_extension/sql/README.md)
- **Title:** customer_vendor_bank_accounts_extension/sql
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **sql artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_vendor_bank_accounts_extension/tests/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_vendor_bank_accounts_extension/tests/README.md)
- **Title:** customer_vendor_bank_accounts_extension/tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **tests artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_vendor_bank_accounts_extension/ui/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/customer_vendor_bank_accounts_extension/ui/README.md)
- **Title:** customer_vendor_bank_accounts_extension/ui
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **ui artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/examples/workflows/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/workflows/README.md)
- **Title:** Workflow Examples
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Sample workflow definitions for the `dibaso_workflows` DSL. Each YAML file is valid against `WorkflowDefinitionDSL` and can be used as a starting point for your own workflows.
- **Purpose section:** ⚠ missing
- **Key sections:** Catalog, Validate a definition, Run a definition end-to-end (in-process), Test timer / retry behavior in microseconds, Replaying an existing run, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/infra/ai/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/infra/ai/README.md)
- **Title:** infra/ai
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds AI-related infrastructure configuration files for local and on-prem development — primarily model registry definitions used by the AI runtime layer.
- **Key sections:** Purpose, Contents, Configured providers, Current status, Relationship to AI runtime, Configuration precedence, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/infra/caddy/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/infra/caddy/README.md)
- **Title:** infra/caddy
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the Caddy reverse-proxy configuration and Dockerfile used for local HTTPS (dev-secure mode) in the compose stack.
- **Key sections:** Purpose, Contents, How local HTTPS / dev-secure mode uses these files, What not to edit casually, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/infra/garage/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/infra/garage/README.md)
- **Title:** infra/garage
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Garage (S3-compatible object storage) configuration for local and on-prem development. Garage serves as the framework's object-storage abstraction layer for artifacts, evidence, and reports.
- **Key sections:** Purpose, Key files, Role in framework, Current maturity, Runtime defaults (local compose), Automatic bootstrap in compose, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/infra/grafana/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/infra/grafana/README.md)
- **Title:** infra/grafana
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains Grafana dashboard definitions for the framework's local observability stack.
- **Key sections:** Purpose, Contents, How dashboards are provisioned, Relationship to observability plan, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/infra/keycloak/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/infra/keycloak/README.md)
- **Title:** infra/keycloak
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Reference Keycloak realm/bootstrap assets for local and on-prem development. This directory provides the identity provider configuration used by the compose stack.
- **Key sections:** Purpose, Key files, Realm export purpose, Local dev assumptions, Security warnings, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/infra/otel/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/infra/otel/README.md)
- **Title:** infra/otel
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** OpenTelemetry Collector configuration and observability-stack integration for local/on-prem development. The OTEL Collector is the central telemetry pipeline for the framework.
- **Key sections:** Purpose, Key files, OTEL Collector role, Trace / metric / log expectations, Validation, Safety rules, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/infra/postgres/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/infra/postgres/README.md)
- **Title:** infra/postgres
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory defines the framework-side PostgreSQL integration boundaries: - bootstrap SQL for the local stack - base schema guidance
- **Key sections:** Purpose, Important subdirectory, Design rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/infra/postgres/initdb/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/infra/postgres/initdb/README.md)
- **Title:** infra/postgres/initdb
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Bootstrap SQL files for local development and framework-owned base schema setup.
- **Key sections:** Purpose, Key files, Usage notes, Safety rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/infra/prometheus/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/infra/prometheus/README.md)
- **Title:** infra/prometheus
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains Prometheus scrape configuration and alert rules for local development and observability validation.
- **Key sections:** Purpose, Contents, Scrape config, Alert rules, How to validate locally, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_address/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_address/README.md)
- **Title:** dibaso_address
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-12-08
- **Summary:** Resolves postal addresses to official reference ids: country providers, sources, import and a deterministic resolver. - **Street key** (`street.py`): `split_street_line` and the language-neutral `street_key`
- **Key sections:** Purpose, Configuration, Data and attribution, Dependencies, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_ai_runtime/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_ai_runtime/README.md)
- **Title:** dibaso_ai_runtime
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_ai_runtime` is the shared AI-provider runtime layer for the public framework. It provides: - provider abstraction
- **Key sections:** Purpose, Responsibilities, What this package does not do, Related docs, Testing, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_collaboration/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_collaboration/README.md)
- **Title:** dibaso_collaboration
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_collaboration` is the shared collaboration library for the Collaboration Foundation. It contains contracts, domain models, repository functions, authorization helpers, event wrappers, and service orchestration — consumed by `core_api` routes and `job_worker` jobs.
- **Key sections:** Purpose, Responsibilities, Key modules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_common/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_common/README.md)
- **Title:** dibaso_common
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_common` is the shared Python infrastructure library for the public framework.
- **Key sections:** Purpose, Responsibilities, Important sub-areas, Example, Related docs, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_common/src/dibaso_common/observability/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_common/src/dibaso_common/observability/README.md)
- **Title:** dibaso_common.observability
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This package contains the shared observability substrate used by dibaso backend services.
- **Key sections:** Purpose, Responsibilities, Design rule, Related docs, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_composition/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_composition/README.md)
- **Title:** dibaso_composition
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_composition` implements the **Core Composition Framework (CCF)** for the public repo.
- **Key sections:** Purpose, Responsibilities, Current scope, Key modules, Related docs, Event envelope integration
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_enterprise_core_client/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_enterprise_core_client/README.md)
- **Title:** dibaso_enterprise_core_client
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Canonical typed client for the **Enterprise Core** external service boundary. Applications use this client directly to communicate with the Enterprise Core RAG service — the `DIBASO_ENTERPRISE_CORE_BASE_URL` environment variable determines the target (real service,
- **Key sections:** Purpose, Classification, Routing model, Resilience, Usage, Related docs, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_enterprise_core_contracts/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_enterprise_core_contracts/README.md)
- **Title:** dibaso_enterprise_core_contracts
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Public typed contracts (Pydantic models) for the **Enterprise Core** external service boundary. These models define the data shapes exchanged between dibaso-core applications and the external ORPRA.AI Enterprise Core RAG service.
- **Key sections:** Purpose, Classification, What lives here, What does NOT live here, Usage, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_examples/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_examples/README.md)
- **Title:** dibaso_examples
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_examples` contains public, runnable example logic used to demonstrate how the framework is meant to be extended and consumed. This library is the **runtime home** for example domains — it provides the actual routers, metadata, and endpoints that power the example scenarios.
- **Key sections:** Purpose, Responsibilities, Typical contents, Public flagship workflow, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_query_catalog/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_query_catalog/README.md)
- **Title:** dibaso_query_catalog
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This library implements the core query catalog pipeline: - **Compiler** (`compiler.py`): Turns `QuerySpec` definitions into compiled `QueryContract` entries stored in `platform.query_catalog`. - **Repository** (`repository.py`): Async CRUD for `platform.query_catalog` and `platform.query_catalog_audit`.
- **Key sections:** Purpose, Dependencies, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_query_contracts/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_query_contracts/README.md)
- **Title:** dibaso_query_contracts
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This library defines the shared data contracts used across the query catalog pipeline: - **Enumerations**: `QueryClass`, `ProjectionMode`, `OwnerKind`, `BundleMode`, `ApprovalMethod`, `FieldClassification`, `VisibilityScope`, `MaskingPolicy` - **Catalog entries**: `ColumnCatalogEntry`, `RelationshipCatalogEntry`
- **Key sections:** Purpose, Usage, Dependencies, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_query_introspection/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_query_introspection/README.md)
- **Title:** dibaso_query_introspection
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This library scans metadata sources and produces `ColumnCatalogEntry` and `RelationshipCatalogEntry` objects: - **sqlalchemy_scan** (`sqlalchemy_scan.py`): Scans SQLAlchemy `MetaData` objects (framework + example), reads `Column.info` dicts, emits catalog entries. - **extension_scan** (`extension_scan.py`): Scans CCF extension snapshots for extension-owned columns and relationships.
- **Key sections:** Purpose, Dependencies, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_rust_bindings/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_rust_bindings/README.md)
- **Title:** dibaso_rust_bindings
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_rust_bindings` is the Python-facing binding layer for Rust code used by the framework.
- **Key sections:** Purpose, Responsibilities, Rules, Exposed surface (current), Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_testkit/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_testkit/README.md)
- **Title:** dibaso_testkit
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_testkit` provides testing helpers for isolated, deterministic integration and system tests.
- **Key sections:** Purpose, Responsibilities, Example uses, Related docs, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_ui_runtime/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_ui_runtime/README.md)
- **Title:** dibaso_ui_runtime
- **Audience:** ⚠ missing
- **Last reviewed:** ⚠ missing
- **Summary:** Framework-level generic entity UI runtime for the dibaso platform.
- **Purpose section:** ⚠ missing
- **Key sections:** Status, Public surface, Generic delete routes
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_workflows/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_workflows/README.md)
- **Title:** dibaso_workflows
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** production-ready native track (N0–N6, N9, N10 complete — see `_devel/130_native_vs_temporal.yaml`)
- **Purpose section:** ⚠ missing
- **Key sections:** TL;DR, Why another workflow engine?, Architecture at a glance, Module map, The deterministic zone (and why it matters), Status, outcome, and i18n — one source of truth, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/packages/dibaso-chat/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/packages/dibaso-chat/README.md)
- **Title:** @dibaso/chat
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Omnibar, chat-shell, and related UI primitives for dibaso.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/packages/dibaso-formatting/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/packages/dibaso-formatting/README.md)
- **Title:** @dibaso/formatting
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Safe formatting and presentation-rule helpers for list/card rendering.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/packages/dibaso-grid/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/packages/dibaso-grid/README.md)
- **Title:** @dibaso/grid
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Thin internal Svelte wrapper around AG Grid JavaScript core for list-heavy business views.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/packages/dibaso-ui-contracts/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/packages/dibaso-ui-contracts/README.md)
- **Title:** @dibaso/ui-contracts
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Shared frontend TypeScript/Zod contracts for entity schemas, list/card view metadata, omnibar results, formatting rules, and personalization state.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/packages/dibaso-ui-renderer/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/packages/dibaso-ui-renderer/README.md)
- **Title:** @dibaso/ui-renderer
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Metadata-driven card/detail rendering primitives for the dibaso UI shell.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/scripts/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/scripts/README.md)
- **Title:** scripts
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains operational helper scripts for local development, release packaging, artifact verification, lockfile checks, and convenience tooling.
- **Key sections:** Purpose, Important scripts, CI usage, Required preflight, Rule, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/scripts/skill_extractor/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/scripts/skill_extractor/README.md)
- **Title:** Skill Extractor Swarm
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Governed repository-analysis pipeline that extracts machine-readable agent skills (tools) from the dibaso-core codebase. Every extracted capability carries **implementation status**, **phase status**, **scope classification**, and **confidence** metadata — ensuring no hallucinated, stale, or unsafe tools are emitted.
- **Key sections:** Purpose, Architecture, Multi-catalog output, Quick start, CLI options, Examples, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/tests/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/tests/README.md)
- **Title:** Top-level tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Top-level test layout for the public framework. Tests are organized into a three-tier pyramid.
- **Key sections:** Purpose, Testing pyramid, Running tests, Phase sign-off relevance, Rules, Related docs, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/tests/fixtures/extensions/bad_destructive_migration/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/tests/fixtures/extensions/bad_destructive_migration/README.md)
- **Title:** Bad Destructive Migration Fixture
- **Audience:** ⚠ missing
- **Last reviewed:** ⚠ missing
- **Summary:** This fixture is intentionally unsafe. It is schema-valid so approval-denial tests can exercise the real extension approval path, but its migration attempts to drop `platform.tenant` and must be denied by deterministic admission before any human approval task is reachable.
- **Purpose section:** ⚠ missing
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/tests/integration/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/tests/integration/README.md)
- **Title:** Integration tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Integration tests that exercise APIs, DB flows, migrations, and service interactions in a controlled environment. These tests validate that components work correctly together and are critical for Phase 1 sign-off.
- **Key sections:** Purpose, What belongs here, Running, Milestone status, Rules, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/tests/load/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/tests/load/README.md)
- **Title:** Load tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Load, stress, and resilience validation for the framework. This area is currently scaffolding-heavy — it should grow as Phase 1 sign-off approaches.
- **Key sections:** Purpose, What belongs here, Current maturity, Running, Phase 1 sign-off relevance, Rules, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/tests/unit/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/tests/unit/README.md)
- **Title:** Unit tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Fast, isolated tests for pure functions, metadata merging, formatting, planning logic, and other deterministic behavior. Unit tests form the base of the testing pyramid and should run in seconds with no external dependencies.
- **Key sections:** Purpose, What belongs here, Running, Rules, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/wasm/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/wasm/README.md)
- **Title:** wasm
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory is the public placeholder for future **Wasm Skills runtime** work (Phase 4 of the roadmap).
- **Key sections:** Purpose, Current status, Planned scope (Phase 4), Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/README.md)
- **Title:** dibaso-core (Apache 2.0)
- **Audience:** Contributors, integrators, AI agents | **Last reviewed:** 2026-05-29
- **Last reviewed:** 2026-05-29
- **Summary:** dibaso-core is an open framework for building deterministic, agent-ready business applications. It provides metadata-driven UI, MCP-native tool surfaces, governed extension composition, and a fully self-hostable stack — so teams can ship business software that is safe to extend, safe for AI, and safe to run on-prem.
- **Key sections:** North Star, Try it, Run And Test Locally, Purpose, Why this exists, What makes it different, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/agent_api/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/agent_api/README.md)
- **Title:** agent_api
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `agent_api` hosts the public orchestration examples and safe AI-facing flows for the framework. It demonstrates how prompts become plans, previews, HITL states, and deterministic follow-up actions.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Demo endpoints, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/agent_api/alembic/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/agent_api/alembic/README.md)
- **Title:** agent_api Alembic migrations
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds the **service-owned Alembic migration stream** for `agent_api`.
- **Key sections:** Purpose, Rules, Typical commands, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/core_api/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/core_api/README.md)
- **Title:** core_api
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `core_api` is the deterministic backend surface for the public framework. It owns framework-level APIs, service-owned migrations, UI metadata/data endpoints, extension composition endpoints, and session bootstrap primitives.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Depends on, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/core_api/alembic/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/core_api/alembic/README.md)
- **Title:** core_api Alembic migrations
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds the **service-owned Alembic migration stream** for `core_api`.
- **Key sections:** Purpose, Migration layout, Rules, Typical commands, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/edge_gateway/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/edge_gateway/README.md)
- **Title:** edge_gateway
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `edge_gateway` is a **scaffold/placeholder** for the public edge/robotics integration surface. It is intended to demonstrate how an on-prem edge service would fit into the framework without putting proprietary adapters in the public repo.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Depends on, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/enterprise_core_gateway/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/enterprise_core_gateway/README.md)
- **Title:** enterprise_core_gateway
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `enterprise_core_gateway` is an **optional infrastructure-layer proxy/facade** for the external **ORPRA.AI Enterprise Core** RAG service. It delegates all operations to `EnterpriseCoreClient` — it does not implement any RAG logic itself.
- **Key sections:** Purpose, When to deploy the gateway, Routing model, Responsibilities, What this component does NOT own, Local usage, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/enterprise_core_gateway/alembic/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/enterprise_core_gateway/alembic/README.md)
- **Title:** enterprise_core_gateway Alembic migrations
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds the **service-owned Alembic migration stream** for `enterprise_core_gateway`.
- **Key sections:** Purpose, Rules, Typical commands, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/job_worker/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/job_worker/README.md)
- **Title:** job_worker
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `job_worker` is a **scaffold** for the framework-side background execution surface. It is the right place for scheduled jobs, long-running tasks, and maintenance work that should not run on synchronous API request paths.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Job contract, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/mcp_server/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/mcp_server/README.md)
- **Title:** mcp_server
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-11-23
- **Summary:** `mcp_server` exposes a Model Context Protocol (MCP) surface on top of dibaso backend capabilities so external AI tools and IDEs can talk to the framework through a standard interface.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Registered tools, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/mocks/enterprise_core_mock/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/mocks/enterprise_core_mock/README.md)
- **Title:** enterprise_core_mock
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Contract-compliant mock of the external **ORPRA.AI Enterprise Core** RAG service. This mock simulates the Enterprise Core API for local development and CI testing, returning deterministic responses that match the public contract DTOs.
- **Key sections:** Purpose, Classification, What this is, Endpoints, Error modes, Port, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/ui_shell/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/ui_shell/README.md)
- **Title:** ui_shell
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `ui_shell` is the public SvelteKit application shell that demonstrates the metadata-driven list/card UI model, omnibar behavior, session bootstrap, and dynamic routes for dibaso.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Collaboration UI components, Workflow UI pages, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/ui_shell/tests/e2e/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/ui_shell/tests/e2e/README.md)
- **Title:** UI end-to-end tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Playwright-based end-to-end coverage for the SvelteKit UI shell.
- **Key sections:** Purpose, What belongs here, Rules, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/compose/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/compose/README.md)
- **Title:** Local compose stack
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** The compose stack defines the complete local development environment. Services are organized into a **basic** (default) profile and a **full** profile.
- **Key sections:** Purpose, Validate first, Host prerequisites (even with Docker), Docker daemon socket and rootless setups, Building images on IPv6-only / restricted-DNS hosts, Profiles and modes, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/crates/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/crates/README.md)
- **Title:** Rust workspace
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the Rust workspace used for framework hot paths and Python bindings.
- **Key sections:** Purpose, Structure, Shipped Rust modules (PyO3 surface), Current phase relevance, Design rule, Building, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/crates/dibaso_rust_core/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/crates/dibaso_rust_core/README.md)
- **Title:** dibaso_rust_core
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_rust_core` holds pure Rust implementations for performance-sensitive or low-level framework functionality.
- **Key sections:** Purpose, Responsibilities, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/docker/python/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/docker/python/README.md)
- **Title:** docker/python
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains Python-runtime Docker build assets for the framework, including the optional free-threaded build path.
- **Key sections:** Purpose, Contents, When to use, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/docs/_archive/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/docs/_archive/README.md)
- **Title:** docs/_archive
- **Audience:** Contributors, maintainers, AI agents | **Last reviewed:** 2026-05-28
- **Last reviewed:** 2026-05-28
- **Summary:** Hold historical documents that are no longer the current source of truth, preserved for reference only.
- **Key sections:** Purpose, Convention, When to archive, Current source of truth, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/docs/agents/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/docs/agents/README.md)
- **Title:** docs/agents
- **Audience:** AI agents and humans supervising agent-driven changes
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the guidance programming agents need to extend or modify the framework safely.
- **Key sections:** Purpose, Start here, What lives here, Cross-cutting rules (all agents must follow), Rule, Related docs, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/docs/agents/checklists/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/docs/agents/checklists/README.md)
- **Title:** docs/agents/checklists
- **Audience:** AI agents and humans supervising automated work
- **Last reviewed:** 2026-05-28
- **Summary:** This directory stores machine-readable and human-readable checklists that guide safe changes across the repository.
- **Key sections:** Purpose, Typical checklist types, Current checklists, Usage rule, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/docs/agents/examples/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/docs/agents/examples/README.md)
- **Title:** docs/agents/examples
- **Audience:** AI agents and humans
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains example prompts and examples that show future agents how the framework is expected to be extended.
- **Key sections:** Purpose, Typical contents, Rule, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/docs/architecture/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/docs/architecture/README.md)
- **Title:** docs/architecture
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the architecture source-of-truth documents for the public framework.
- **Key sections:** Purpose, Key documents, How to use this directory, Related docs, Current milestone
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/docs/development/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/docs/development/README.md)
- **Title:** docs/development
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains development-focused documentation: guides, references, and setup instructions for contributors working on the framework.
- **Key sections:** Purpose, Current contents, Which docs are current vs historical, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/docs/examples/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/docs/examples/README.md)
- **Title:** docs/examples
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains narrative documentation for major public example domains and extension scenarios. It explains **what the examples demonstrate** and **how they relate to the framework's composition and extension model**.
- **Key sections:** Purpose, What counts as an example, Flagship examples, Phase 1 flagship workflow, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/docs/history/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/docs/history/README.md)
- **Title:** Historical Documentation
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory preserves historical milestone artifacts from completed phases. These documents are retained for audit and reference purposes but are **not** authoritative for current project status.
- **Key sections:** Purpose, Contents, Current status, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/docs/implementation/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/docs/implementation/README.md)
- **Title:** docs/implementation
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains implementation-level documents: plans, validation reports, and technical guides produced during specific development milestones.
- **Key sections:** Purpose, Important: some files are milestone-specific, Current contents, Archive convention, Current source of truth, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/docs/mcp/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/docs/mcp/README.md)
- **Title:** MCP Documentation
- **Audience:** developers, integrators, AI agents
- **Last reviewed:** 2026-11-23
- **Summary:** This directory documents the Model Context Protocol (MCP) surface exposed by the dibaso framework through `apps/mcp_server`.
- **Key sections:** Purpose, Contents, Quick reference, Machine-readable catalog, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/docs/testing/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/docs/testing/README.md)
- **Title:** docs/testing
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory documents the testing philosophy and test harness patterns of the framework.
- **Key sections:** Purpose, Focus areas, Related docs, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_bundle_extension/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_bundle_extension/README.md)
- **Title:** Customer bundle extension example
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains a bundle-style example showing how multiple customer-facing extensions can be composed together into a single deployable unit. Use this example to understand: - extension bundle shape and manifest structure
- **Key sections:** Purpose, What's included, Relationship to customer_master_data_pack, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_linkedin_extension/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_linkedin_extension/README.md)
- **Title:** Customer LinkedIn Profile Extension
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This extension adds a structured `linkedin_profile_url` field to customer contacts. It demonstrates: - a field extension with validation semantics
- **Key sections:** Purpose, Why this example exists, Related docs, Related folders
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_linkedin_extension/deployment/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_linkedin_extension/deployment/README.md)
- **Title:** customer_linkedin_extension/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **deployment artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_linkedin_extension/mcp/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_linkedin_extension/mcp/README.md)
- **Title:** customer_linkedin_extension/mcp
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **mcp artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_linkedin_extension/metadata/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_linkedin_extension/metadata/README.md)
- **Title:** customer_linkedin_extension/metadata
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **metadata artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_linkedin_extension/related_extensions/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_linkedin_extension/related_extensions/README.md)
- **Title:** customer_linkedin_extension/related_extensions
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **related_extensions artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_linkedin_extension/sql/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_linkedin_extension/sql/README.md)
- **Title:** customer_linkedin_extension/sql
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **sql artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_linkedin_extension/tests/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_linkedin_extension/tests/README.md)
- **Title:** customer_linkedin_extension/tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **tests artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_linkedin_extension/ui/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_linkedin_extension/ui/README.md)
- **Title:** customer_linkedin_extension/ui
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **ui artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_master_data_pack/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_master_data_pack/README.md)
- **Title:** customer-master-data-pack
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** A curated built-in bundle that composes the public master-data extensions shipped with the framework: - `customer-notes` - `customer-linkedin-profile`
- **Key sections:** Purpose, Intended usage, Activation notes, Documentation note, Contents, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_master_data_pack/deployment/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_master_data_pack/deployment/README.md)
- **Title:** customer_master_data_pack/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **deployment artifacts** for the `customer_master_data_pack` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_master_data_pack/seed/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_master_data_pack/seed/README.md)
- **Title:** Seed data for customer master data stewardship
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Deterministic seed data used by integration tests and demos of the flagship Customer Master Data Stewardship workflow.
- **Key sections:** Purpose, Contents, Ambiguity outcomes covered, Usage, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_master_data_stewardship/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_master_data_stewardship/README.md)
- **Title:** Customer Master Data Stewardship — Flagship Workflow
- **Audience:** Contributors, integrators, AI agents | **Last reviewed:** 2026-05-28
- **Last reviewed:** 2026-05-28
- **Summary:** This is the **primary public flagship workflow** for the dibaso-core framework. It exercises the full stack end-to-end — deterministic APIs, metadata-driven UI, MCP tools, agent routing, HITL ambiguity handling, evidence, and extensions — through a single coherent customer master-data stewardship story.
- **Key sections:** Purpose, What this directory contains, Why this is the flagship workflow, Quick start, Entry points, Ambiguity scenarios in seed data, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_notes_extension/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_notes_extension/README.md)
- **Title:** Customer Notes Extension Example
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This example shows how **dibaso-core** handles a natural-language schema change request safely: The example demonstrates five generated artifacts: 1. metadata patches
- **Key sections:** Purpose, Alembic migration, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_notes_extension/deployment/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_notes_extension/deployment/README.md)
- **Title:** customer_notes_extension/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **deployment artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_notes_extension/mcp/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_notes_extension/mcp/README.md)
- **Title:** customer_notes_extension/mcp
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **mcp artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_notes_extension/metadata/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_notes_extension/metadata/README.md)
- **Title:** customer_notes_extension/metadata
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **metadata artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_notes_extension/related_extensions/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_notes_extension/related_extensions/README.md)
- **Title:** customer_notes_extension/related_extensions
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **related_extensions artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_notes_extension/sql/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_notes_extension/sql/README.md)
- **Title:** customer_notes_extension/sql
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **sql artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_notes_extension/tests/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_notes_extension/tests/README.md)
- **Title:** customer_notes_extension/tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **tests artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_notes_extension/ui/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_notes_extension/ui/README.md)
- **Title:** customer_notes_extension/ui
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **ui artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_vendor_bank_accounts_extension/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_vendor_bank_accounts_extension/README.md)
- **Title:** Customer & Vendor Bank Accounts Extension
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This extension adds a **master-data aggregate** for bank accounts to the Universal Party Model. It supports: - multiple bank accounts per party
- **Key sections:** Purpose, Security posture, Delivery posture, Notes for contributors, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_vendor_bank_accounts_extension/deployment/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_vendor_bank_accounts_extension/deployment/README.md)
- **Title:** customer_vendor_bank_accounts_extension/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **deployment artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_vendor_bank_accounts_extension/mcp/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_vendor_bank_accounts_extension/mcp/README.md)
- **Title:** customer_vendor_bank_accounts_extension/mcp
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **mcp artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_vendor_bank_accounts_extension/metadata/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_vendor_bank_accounts_extension/metadata/README.md)
- **Title:** customer_vendor_bank_accounts_extension/metadata
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **metadata artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_vendor_bank_accounts_extension/security/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_vendor_bank_accounts_extension/security/README.md)
- **Title:** customer_vendor_bank_accounts_extension/security
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **security artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_vendor_bank_accounts_extension/sql/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_vendor_bank_accounts_extension/sql/README.md)
- **Title:** customer_vendor_bank_accounts_extension/sql
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **sql artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_vendor_bank_accounts_extension/tests/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_vendor_bank_accounts_extension/tests/README.md)
- **Title:** customer_vendor_bank_accounts_extension/tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **tests artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_vendor_bank_accounts_extension/ui/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/customer_vendor_bank_accounts_extension/ui/README.md)
- **Title:** customer_vendor_bank_accounts_extension/ui
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **ui artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/workflows/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/workflows/README.md)
- **Title:** Workflow Examples
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Sample workflow definitions for the `dibaso_workflows` DSL. Each YAML file is valid against `WorkflowDefinitionDSL` and can be used as a starting point for your own workflows.
- **Purpose section:** ⚠ missing
- **Key sections:** Catalog, Validate a definition, Run a definition end-to-end (in-process), Test timer / retry behavior in microseconds, Replaying an existing run, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/infra/ai/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/infra/ai/README.md)
- **Title:** infra/ai
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds AI-related infrastructure configuration files for local and on-prem development — primarily model registry definitions used by the AI runtime layer.
- **Key sections:** Purpose, Contents, Configured providers, Current status, Relationship to AI runtime, Configuration precedence, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/infra/caddy/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/infra/caddy/README.md)
- **Title:** infra/caddy
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the Caddy reverse-proxy configuration and Dockerfile used for local HTTPS (dev-secure mode) in the compose stack.
- **Key sections:** Purpose, Contents, How local HTTPS / dev-secure mode uses these files, What not to edit casually, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/infra/garage/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/infra/garage/README.md)
- **Title:** infra/garage
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Garage (S3-compatible object storage) configuration for local and on-prem development. Garage serves as the framework's object-storage abstraction layer for artifacts, evidence, and reports.
- **Key sections:** Purpose, Key files, Role in framework, Current maturity, Runtime defaults (local compose), Automatic bootstrap in compose, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/infra/grafana/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/infra/grafana/README.md)
- **Title:** infra/grafana
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains Grafana dashboard definitions for the framework's local observability stack.
- **Key sections:** Purpose, Contents, How dashboards are provisioned, Relationship to observability plan, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/infra/keycloak/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/infra/keycloak/README.md)
- **Title:** infra/keycloak
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Reference Keycloak realm/bootstrap assets for local and on-prem development. This directory provides the identity provider configuration used by the compose stack.
- **Key sections:** Purpose, Key files, Realm export purpose, Local dev assumptions, Security warnings, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/infra/otel/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/infra/otel/README.md)
- **Title:** infra/otel
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** OpenTelemetry Collector configuration and observability-stack integration for local/on-prem development. The OTEL Collector is the central telemetry pipeline for the framework.
- **Key sections:** Purpose, Key files, OTEL Collector role, Trace / metric / log expectations, Validation, Safety rules, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/infra/postgres/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/infra/postgres/README.md)
- **Title:** infra/postgres
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory defines the framework-side PostgreSQL integration boundaries: - bootstrap SQL for the local stack - base schema guidance
- **Key sections:** Purpose, Important subdirectory, Design rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/infra/postgres/initdb/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/infra/postgres/initdb/README.md)
- **Title:** infra/postgres/initdb
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Bootstrap SQL files for local development and framework-owned base schema setup.
- **Key sections:** Purpose, Key files, Usage notes, Safety rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/infra/prometheus/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/infra/prometheus/README.md)
- **Title:** infra/prometheus
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains Prometheus scrape configuration and alert rules for local development and observability validation.
- **Key sections:** Purpose, Contents, Scrape config, Alert rules, How to validate locally, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_address/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_address/README.md)
- **Title:** dibaso_address
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-12-08
- **Summary:** Resolves postal addresses to official reference ids: country providers, sources, import and a deterministic resolver. - **Street key** (`street.py`): `split_street_line` and the language-neutral `street_key`
- **Key sections:** Purpose, Configuration, Data and attribution, Dependencies, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_ai_runtime/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_ai_runtime/README.md)
- **Title:** dibaso_ai_runtime
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_ai_runtime` is the shared AI-provider runtime layer for the public framework. It provides: - provider abstraction
- **Key sections:** Purpose, Responsibilities, What this package does not do, Related docs, Testing, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_collaboration/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_collaboration/README.md)
- **Title:** dibaso_collaboration
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_collaboration` is the shared collaboration library for the Collaboration Foundation. It contains contracts, domain models, repository functions, authorization helpers, event wrappers, and service orchestration — consumed by `core_api` routes and `job_worker` jobs.
- **Key sections:** Purpose, Responsibilities, Key modules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_common/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_common/README.md)
- **Title:** dibaso_common
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_common` is the shared Python infrastructure library for the public framework.
- **Key sections:** Purpose, Responsibilities, Important sub-areas, Example, Related docs, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_common/src/dibaso_common/observability/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_common/src/dibaso_common/observability/README.md)
- **Title:** dibaso_common.observability
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This package contains the shared observability substrate used by dibaso backend services.
- **Key sections:** Purpose, Responsibilities, Design rule, Related docs, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_composition/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_composition/README.md)
- **Title:** dibaso_composition
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_composition` implements the **Core Composition Framework (CCF)** for the public repo.
- **Key sections:** Purpose, Responsibilities, Current scope, Key modules, Related docs, Event envelope integration
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_enterprise_core_client/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_enterprise_core_client/README.md)
- **Title:** dibaso_enterprise_core_client
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Canonical typed client for the **Enterprise Core** external service boundary. Applications use this client directly to communicate with the Enterprise Core RAG service — the `DIBASO_ENTERPRISE_CORE_BASE_URL` environment variable determines the target (real service,
- **Key sections:** Purpose, Classification, Routing model, Resilience, Usage, Related docs, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_enterprise_core_contracts/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_enterprise_core_contracts/README.md)
- **Title:** dibaso_enterprise_core_contracts
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Public typed contracts (Pydantic models) for the **Enterprise Core** external service boundary. These models define the data shapes exchanged between dibaso-core applications and the external ORPRA.AI Enterprise Core RAG service.
- **Key sections:** Purpose, Classification, What lives here, What does NOT live here, Usage, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_examples/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_examples/README.md)
- **Title:** dibaso_examples
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_examples` contains public, runnable example logic used to demonstrate how the framework is meant to be extended and consumed. This library is the **runtime home** for example domains — it provides the actual routers, metadata, and endpoints that power the example scenarios.
- **Key sections:** Purpose, Responsibilities, Typical contents, Public flagship workflow, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_query_catalog/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_query_catalog/README.md)
- **Title:** dibaso_query_catalog
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This library implements the core query catalog pipeline: - **Compiler** (`compiler.py`): Turns `QuerySpec` definitions into compiled `QueryContract` entries stored in `platform.query_catalog`. - **Repository** (`repository.py`): Async CRUD for `platform.query_catalog` and `platform.query_catalog_audit`.
- **Key sections:** Purpose, Dependencies, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_query_contracts/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_query_contracts/README.md)
- **Title:** dibaso_query_contracts
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This library defines the shared data contracts used across the query catalog pipeline: - **Enumerations**: `QueryClass`, `ProjectionMode`, `OwnerKind`, `BundleMode`, `ApprovalMethod`, `FieldClassification`, `VisibilityScope`, `MaskingPolicy` - **Catalog entries**: `ColumnCatalogEntry`, `RelationshipCatalogEntry`
- **Key sections:** Purpose, Usage, Dependencies, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_query_introspection/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_query_introspection/README.md)
- **Title:** dibaso_query_introspection
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This library scans metadata sources and produces `ColumnCatalogEntry` and `RelationshipCatalogEntry` objects: - **sqlalchemy_scan** (`sqlalchemy_scan.py`): Scans SQLAlchemy `MetaData` objects (framework + example), reads `Column.info` dicts, emits catalog entries. - **extension_scan** (`extension_scan.py`): Scans CCF extension snapshots for extension-owned columns and relationships.
- **Key sections:** Purpose, Dependencies, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_rust_bindings/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_rust_bindings/README.md)
- **Title:** dibaso_rust_bindings
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_rust_bindings` is the Python-facing binding layer for Rust code used by the framework.
- **Key sections:** Purpose, Responsibilities, Rules, Exposed surface (current), Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_testkit/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_testkit/README.md)
- **Title:** dibaso_testkit
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_testkit` provides testing helpers for isolated, deterministic integration and system tests.
- **Key sections:** Purpose, Responsibilities, Example uses, Related docs, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_ui_runtime/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_ui_runtime/README.md)
- **Title:** dibaso_ui_runtime
- **Audience:** ⚠ missing
- **Last reviewed:** ⚠ missing
- **Summary:** Framework-level generic entity UI runtime for the dibaso platform.
- **Purpose section:** ⚠ missing
- **Key sections:** Status, Public surface, Generic delete routes
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_workflows/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_workflows/README.md)
- **Title:** dibaso_workflows
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** production-ready native track (N0–N6, N9, N10 complete — see `_devel/130_native_vs_temporal.yaml`)
- **Purpose section:** ⚠ missing
- **Key sections:** TL;DR, Why another workflow engine?, Architecture at a glance, Module map, The deterministic zone (and why it matters), Status, outcome, and i18n — one source of truth, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/packages/dibaso-chat/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/packages/dibaso-chat/README.md)
- **Title:** @dibaso/chat
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Omnibar, chat-shell, and related UI primitives for dibaso.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/packages/dibaso-formatting/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/packages/dibaso-formatting/README.md)
- **Title:** @dibaso/formatting
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Safe formatting and presentation-rule helpers for list/card rendering.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/packages/dibaso-grid/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/packages/dibaso-grid/README.md)
- **Title:** @dibaso/grid
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Thin internal Svelte wrapper around AG Grid JavaScript core for list-heavy business views.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/packages/dibaso-ui-contracts/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/packages/dibaso-ui-contracts/README.md)
- **Title:** @dibaso/ui-contracts
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Shared frontend TypeScript/Zod contracts for entity schemas, list/card view metadata, omnibar results, formatting rules, and personalization state.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/packages/dibaso-ui-renderer/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/packages/dibaso-ui-renderer/README.md)
- **Title:** @dibaso/ui-renderer
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Metadata-driven card/detail rendering primitives for the dibaso UI shell.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/scripts/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/scripts/README.md)
- **Title:** scripts
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains operational helper scripts for local development, release packaging, artifact verification, lockfile checks, and convenience tooling.
- **Key sections:** Purpose, Important scripts, CI usage, Required preflight, Rule, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/scripts/skill_extractor/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/scripts/skill_extractor/README.md)
- **Title:** Skill Extractor Swarm
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Governed repository-analysis pipeline that extracts machine-readable agent skills (tools) from the dibaso-core codebase. Every extracted capability carries **implementation status**, **phase status**, **scope classification**, and **confidence** metadata — ensuring no hallucinated, stale, or unsafe tools are emitted.
- **Key sections:** Purpose, Architecture, Multi-catalog output, Quick start, CLI options, Examples, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/tests/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/tests/README.md)
- **Title:** Top-level tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Top-level test layout for the public framework. Tests are organized into a three-tier pyramid.
- **Key sections:** Purpose, Testing pyramid, Running tests, Phase sign-off relevance, Rules, Related docs, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/tests/fixtures/extensions/bad_destructive_migration/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/tests/fixtures/extensions/bad_destructive_migration/README.md)
- **Title:** Bad Destructive Migration Fixture
- **Audience:** ⚠ missing
- **Last reviewed:** ⚠ missing
- **Summary:** This fixture is intentionally unsafe. It is schema-valid so approval-denial tests can exercise the real extension approval path, but its migration attempts to drop `platform.tenant` and must be denied by deterministic admission before any human approval task is reachable.
- **Purpose section:** ⚠ missing
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/tests/integration/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/tests/integration/README.md)
- **Title:** Integration tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Integration tests that exercise APIs, DB flows, migrations, and service interactions in a controlled environment. These tests validate that components work correctly together and are critical for Phase 1 sign-off.
- **Key sections:** Purpose, What belongs here, Running, Milestone status, Rules, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/tests/load/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/tests/load/README.md)
- **Title:** Load tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Load, stress, and resilience validation for the framework. This area is currently scaffolding-heavy — it should grow as Phase 1 sign-off approaches.
- **Key sections:** Purpose, What belongs here, Current maturity, Running, Phase 1 sign-off relevance, Rules, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/tests/unit/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/tests/unit/README.md)
- **Title:** Unit tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Fast, isolated tests for pure functions, metadata merging, formatting, planning logic, and other deterministic behavior. Unit tests form the base of the testing pyramid and should run in seconds with no external dependencies.
- **Key sections:** Purpose, What belongs here, Running, Rules, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/wasm/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/wasm/README.md)
- **Title:** wasm
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory is the public placeholder for future **Wasm Skills runtime** work (Phase 4 of the roadmap).
- **Key sections:** Purpose, Current status, Planned scope (Phase 4), Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/README.md)
- **Title:** dibaso-core (Apache 2.0)
- **Audience:** Contributors, integrators, AI agents | **Last reviewed:** 2026-05-29
- **Last reviewed:** 2026-05-29
- **Summary:** dibaso-core is an open framework for building deterministic, agent-ready business applications. It provides metadata-driven UI, MCP-native tool surfaces, governed extension composition, and a fully self-hostable stack — so teams can ship business software that is safe to extend, safe for AI, and safe to run on-prem.
- **Key sections:** North Star, Try it, Run And Test Locally, Purpose, Why this exists, What makes it different, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/apps/agent_api/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/apps/agent_api/README.md)
- **Title:** agent_api
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `agent_api` hosts the public orchestration examples and safe AI-facing flows for the framework. It demonstrates how prompts become plans, previews, HITL states, and deterministic follow-up actions.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Demo endpoints, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/apps/agent_api/alembic/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/apps/agent_api/alembic/README.md)
- **Title:** agent_api Alembic migrations
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds the **service-owned Alembic migration stream** for `agent_api`.
- **Key sections:** Purpose, Rules, Typical commands, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/apps/core_api/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/apps/core_api/README.md)
- **Title:** core_api
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `core_api` is the deterministic backend surface for the public framework. It owns framework-level APIs, service-owned migrations, UI metadata/data endpoints, extension composition endpoints, and session bootstrap primitives.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Depends on, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/apps/core_api/alembic/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/apps/core_api/alembic/README.md)
- **Title:** core_api Alembic migrations
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds the **service-owned Alembic migration stream** for `core_api`.
- **Key sections:** Purpose, Migration layout, Rules, Typical commands, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/apps/edge_gateway/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/apps/edge_gateway/README.md)
- **Title:** edge_gateway
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `edge_gateway` is a **scaffold/placeholder** for the public edge/robotics integration surface. It is intended to demonstrate how an on-prem edge service would fit into the framework without putting proprietary adapters in the public repo.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Depends on, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/apps/enterprise_core_gateway/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/apps/enterprise_core_gateway/README.md)
- **Title:** enterprise_core_gateway
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `enterprise_core_gateway` is an **optional infrastructure-layer proxy/facade** for the external **ORPRA.AI Enterprise Core** RAG service. It delegates all operations to `EnterpriseCoreClient` — it does not implement any RAG logic itself.
- **Key sections:** Purpose, When to deploy the gateway, Routing model, Responsibilities, What this component does NOT own, Local usage, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/apps/enterprise_core_gateway/alembic/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/apps/enterprise_core_gateway/alembic/README.md)
- **Title:** enterprise_core_gateway Alembic migrations
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds the **service-owned Alembic migration stream** for `enterprise_core_gateway`.
- **Key sections:** Purpose, Rules, Typical commands, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/apps/job_worker/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/apps/job_worker/README.md)
- **Title:** job_worker
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `job_worker` is a **scaffold** for the framework-side background execution surface. It is the right place for scheduled jobs, long-running tasks, and maintenance work that should not run on synchronous API request paths.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Job contract, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/apps/mcp_server/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/apps/mcp_server/README.md)
- **Title:** mcp_server
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-11-23
- **Summary:** `mcp_server` exposes a Model Context Protocol (MCP) surface on top of dibaso backend capabilities so external AI tools and IDEs can talk to the framework through a standard interface.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Registered tools, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/apps/mocks/enterprise_core_mock/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/apps/mocks/enterprise_core_mock/README.md)
- **Title:** enterprise_core_mock
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Contract-compliant mock of the external **ORPRA.AI Enterprise Core** RAG service. This mock simulates the Enterprise Core API for local development and CI testing, returning deterministic responses that match the public contract DTOs.
- **Key sections:** Purpose, Classification, What this is, Endpoints, Error modes, Port, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/apps/ui_shell/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/apps/ui_shell/README.md)
- **Title:** ui_shell
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `ui_shell` is the public SvelteKit application shell that demonstrates the metadata-driven list/card UI model, omnibar behavior, session bootstrap, and dynamic routes for dibaso.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Collaboration UI components, Workflow UI pages, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/apps/ui_shell/tests/e2e/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/apps/ui_shell/tests/e2e/README.md)
- **Title:** UI end-to-end tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Playwright-based end-to-end coverage for the SvelteKit UI shell.
- **Key sections:** Purpose, What belongs here, Rules, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/compose/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/compose/README.md)
- **Title:** Local compose stack
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** The compose stack defines the complete local development environment. Services are organized into a **basic** (default) profile and a **full** profile.
- **Key sections:** Purpose, Validate first, Host prerequisites (even with Docker), Docker daemon socket and rootless setups, Building images on IPv6-only / restricted-DNS hosts, Profiles and modes, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/crates/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/crates/README.md)
- **Title:** Rust workspace
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the Rust workspace used for framework hot paths and Python bindings.
- **Key sections:** Purpose, Structure, Shipped Rust modules (PyO3 surface), Current phase relevance, Design rule, Building, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/crates/dibaso_rust_core/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/crates/dibaso_rust_core/README.md)
- **Title:** dibaso_rust_core
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_rust_core` holds pure Rust implementations for performance-sensitive or low-level framework functionality.
- **Key sections:** Purpose, Responsibilities, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/docker/python/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/docker/python/README.md)
- **Title:** docker/python
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains Python-runtime Docker build assets for the framework, including the optional free-threaded build path.
- **Key sections:** Purpose, Contents, When to use, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/docs/_archive/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/docs/_archive/README.md)
- **Title:** docs/_archive
- **Audience:** Contributors, maintainers, AI agents | **Last reviewed:** 2026-05-28
- **Last reviewed:** 2026-05-28
- **Summary:** Hold historical documents that are no longer the current source of truth, preserved for reference only.
- **Key sections:** Purpose, Convention, When to archive, Current source of truth, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/docs/agents/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/docs/agents/README.md)
- **Title:** docs/agents
- **Audience:** AI agents and humans supervising agent-driven changes
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the guidance programming agents need to extend or modify the framework safely.
- **Key sections:** Purpose, Start here, What lives here, Cross-cutting rules (all agents must follow), Rule, Related docs, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/docs/agents/checklists/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/docs/agents/checklists/README.md)
- **Title:** docs/agents/checklists
- **Audience:** AI agents and humans supervising automated work
- **Last reviewed:** 2026-05-28
- **Summary:** This directory stores machine-readable and human-readable checklists that guide safe changes across the repository.
- **Key sections:** Purpose, Typical checklist types, Current checklists, Usage rule, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/docs/agents/examples/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/docs/agents/examples/README.md)
- **Title:** docs/agents/examples
- **Audience:** AI agents and humans
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains example prompts and examples that show future agents how the framework is expected to be extended.
- **Key sections:** Purpose, Typical contents, Rule, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/docs/architecture/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/docs/architecture/README.md)
- **Title:** docs/architecture
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the architecture source-of-truth documents for the public framework.
- **Key sections:** Purpose, Key documents, How to use this directory, Related docs, Current milestone
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/docs/development/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/docs/development/README.md)
- **Title:** docs/development
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains development-focused documentation: guides, references, and setup instructions for contributors working on the framework.
- **Key sections:** Purpose, Current contents, Which docs are current vs historical, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/docs/examples/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/docs/examples/README.md)
- **Title:** docs/examples
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains narrative documentation for major public example domains and extension scenarios. It explains **what the examples demonstrate** and **how they relate to the framework's composition and extension model**.
- **Key sections:** Purpose, What counts as an example, Flagship examples, Phase 1 flagship workflow, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/docs/history/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/docs/history/README.md)
- **Title:** Historical Documentation
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory preserves historical milestone artifacts from completed phases. These documents are retained for audit and reference purposes but are **not** authoritative for current project status.
- **Key sections:** Purpose, Contents, Current status, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/docs/implementation/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/docs/implementation/README.md)
- **Title:** docs/implementation
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains implementation-level documents: plans, validation reports, and technical guides produced during specific development milestones.
- **Key sections:** Purpose, Important: some files are milestone-specific, Current contents, Archive convention, Current source of truth, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/docs/mcp/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/docs/mcp/README.md)
- **Title:** MCP Documentation
- **Audience:** developers, integrators, AI agents
- **Last reviewed:** 2026-11-23
- **Summary:** This directory documents the Model Context Protocol (MCP) surface exposed by the dibaso framework through `apps/mcp_server`.
- **Key sections:** Purpose, Contents, Quick reference, Machine-readable catalog, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/docs/testing/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/docs/testing/README.md)
- **Title:** docs/testing
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory documents the testing philosophy and test harness patterns of the framework.
- **Key sections:** Purpose, Focus areas, Related docs, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_bundle_extension/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_bundle_extension/README.md)
- **Title:** Customer bundle extension example
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains a bundle-style example showing how multiple customer-facing extensions can be composed together into a single deployable unit. Use this example to understand: - extension bundle shape and manifest structure
- **Key sections:** Purpose, What's included, Relationship to customer_master_data_pack, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_linkedin_extension/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_linkedin_extension/README.md)
- **Title:** Customer LinkedIn Profile Extension
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This extension adds a structured `linkedin_profile_url` field to customer contacts. It demonstrates: - a field extension with validation semantics
- **Key sections:** Purpose, Why this example exists, Related docs, Related folders
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_linkedin_extension/deployment/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_linkedin_extension/deployment/README.md)
- **Title:** customer_linkedin_extension/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **deployment artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_linkedin_extension/mcp/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_linkedin_extension/mcp/README.md)
- **Title:** customer_linkedin_extension/mcp
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **mcp artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_linkedin_extension/metadata/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_linkedin_extension/metadata/README.md)
- **Title:** customer_linkedin_extension/metadata
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **metadata artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_linkedin_extension/related_extensions/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_linkedin_extension/related_extensions/README.md)
- **Title:** customer_linkedin_extension/related_extensions
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **related_extensions artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_linkedin_extension/sql/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_linkedin_extension/sql/README.md)
- **Title:** customer_linkedin_extension/sql
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **sql artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_linkedin_extension/tests/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_linkedin_extension/tests/README.md)
- **Title:** customer_linkedin_extension/tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **tests artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_linkedin_extension/ui/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_linkedin_extension/ui/README.md)
- **Title:** customer_linkedin_extension/ui
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **ui artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_master_data_pack/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_master_data_pack/README.md)
- **Title:** customer-master-data-pack
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** A curated built-in bundle that composes the public master-data extensions shipped with the framework: - `customer-notes` - `customer-linkedin-profile`
- **Key sections:** Purpose, Intended usage, Activation notes, Documentation note, Contents, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_master_data_pack/deployment/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_master_data_pack/deployment/README.md)
- **Title:** customer_master_data_pack/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **deployment artifacts** for the `customer_master_data_pack` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_master_data_pack/seed/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_master_data_pack/seed/README.md)
- **Title:** Seed data for customer master data stewardship
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Deterministic seed data used by integration tests and demos of the flagship Customer Master Data Stewardship workflow.
- **Key sections:** Purpose, Contents, Ambiguity outcomes covered, Usage, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_master_data_stewardship/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_master_data_stewardship/README.md)
- **Title:** Customer Master Data Stewardship — Flagship Workflow
- **Audience:** Contributors, integrators, AI agents | **Last reviewed:** 2026-05-28
- **Last reviewed:** 2026-05-28
- **Summary:** This is the **primary public flagship workflow** for the dibaso-core framework. It exercises the full stack end-to-end — deterministic APIs, metadata-driven UI, MCP tools, agent routing, HITL ambiguity handling, evidence, and extensions — through a single coherent customer master-data stewardship story.
- **Key sections:** Purpose, What this directory contains, Why this is the flagship workflow, Quick start, Entry points, Ambiguity scenarios in seed data, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_notes_extension/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_notes_extension/README.md)
- **Title:** Customer Notes Extension Example
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This example shows how **dibaso-core** handles a natural-language schema change request safely: The example demonstrates five generated artifacts: 1. metadata patches
- **Key sections:** Purpose, Alembic migration, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_notes_extension/deployment/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_notes_extension/deployment/README.md)
- **Title:** customer_notes_extension/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **deployment artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_notes_extension/mcp/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_notes_extension/mcp/README.md)
- **Title:** customer_notes_extension/mcp
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **mcp artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_notes_extension/metadata/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_notes_extension/metadata/README.md)
- **Title:** customer_notes_extension/metadata
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **metadata artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_notes_extension/related_extensions/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_notes_extension/related_extensions/README.md)
- **Title:** customer_notes_extension/related_extensions
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **related_extensions artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_notes_extension/sql/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_notes_extension/sql/README.md)
- **Title:** customer_notes_extension/sql
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **sql artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_notes_extension/tests/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_notes_extension/tests/README.md)
- **Title:** customer_notes_extension/tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **tests artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_notes_extension/ui/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_notes_extension/ui/README.md)
- **Title:** customer_notes_extension/ui
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **ui artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_vendor_bank_accounts_extension/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_vendor_bank_accounts_extension/README.md)
- **Title:** Customer & Vendor Bank Accounts Extension
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This extension adds a **master-data aggregate** for bank accounts to the Universal Party Model. It supports: - multiple bank accounts per party
- **Key sections:** Purpose, Security posture, Delivery posture, Notes for contributors, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_vendor_bank_accounts_extension/deployment/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_vendor_bank_accounts_extension/deployment/README.md)
- **Title:** customer_vendor_bank_accounts_extension/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **deployment artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_vendor_bank_accounts_extension/mcp/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_vendor_bank_accounts_extension/mcp/README.md)
- **Title:** customer_vendor_bank_accounts_extension/mcp
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **mcp artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_vendor_bank_accounts_extension/metadata/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_vendor_bank_accounts_extension/metadata/README.md)
- **Title:** customer_vendor_bank_accounts_extension/metadata
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **metadata artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_vendor_bank_accounts_extension/security/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_vendor_bank_accounts_extension/security/README.md)
- **Title:** customer_vendor_bank_accounts_extension/security
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **security artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_vendor_bank_accounts_extension/sql/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_vendor_bank_accounts_extension/sql/README.md)
- **Title:** customer_vendor_bank_accounts_extension/sql
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **sql artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_vendor_bank_accounts_extension/tests/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_vendor_bank_accounts_extension/tests/README.md)
- **Title:** customer_vendor_bank_accounts_extension/tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **tests artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_vendor_bank_accounts_extension/ui/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/customer_vendor_bank_accounts_extension/ui/README.md)
- **Title:** customer_vendor_bank_accounts_extension/ui
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **ui artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/examples/workflows/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/workflows/README.md)
- **Title:** Workflow Examples
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Sample workflow definitions for the `dibaso_workflows` DSL. Each YAML file is valid against `WorkflowDefinitionDSL` and can be used as a starting point for your own workflows.
- **Purpose section:** ⚠ missing
- **Key sections:** Catalog, Validate a definition, Run a definition end-to-end (in-process), Test timer / retry behavior in microseconds, Replaying an existing run, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/infra/ai/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/infra/ai/README.md)
- **Title:** infra/ai
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds AI-related infrastructure configuration files for local and on-prem development — primarily model registry definitions used by the AI runtime layer.
- **Key sections:** Purpose, Contents, Configured providers, Current status, Relationship to AI runtime, Configuration precedence, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/infra/caddy/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/infra/caddy/README.md)
- **Title:** infra/caddy
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the Caddy reverse-proxy configuration and Dockerfile used for local HTTPS (dev-secure mode) in the compose stack.
- **Key sections:** Purpose, Contents, How local HTTPS / dev-secure mode uses these files, What not to edit casually, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/infra/garage/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/infra/garage/README.md)
- **Title:** infra/garage
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Garage (S3-compatible object storage) configuration for local and on-prem development. Garage serves as the framework's object-storage abstraction layer for artifacts, evidence, and reports.
- **Key sections:** Purpose, Key files, Role in framework, Current maturity, Runtime defaults (local compose), Automatic bootstrap in compose, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/infra/grafana/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/infra/grafana/README.md)
- **Title:** infra/grafana
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains Grafana dashboard definitions for the framework's local observability stack.
- **Key sections:** Purpose, Contents, How dashboards are provisioned, Relationship to observability plan, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/infra/keycloak/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/infra/keycloak/README.md)
- **Title:** infra/keycloak
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Reference Keycloak realm/bootstrap assets for local and on-prem development. This directory provides the identity provider configuration used by the compose stack.
- **Key sections:** Purpose, Key files, Realm export purpose, Local dev assumptions, Security warnings, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/infra/otel/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/infra/otel/README.md)
- **Title:** infra/otel
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** OpenTelemetry Collector configuration and observability-stack integration for local/on-prem development. The OTEL Collector is the central telemetry pipeline for the framework.
- **Key sections:** Purpose, Key files, OTEL Collector role, Trace / metric / log expectations, Validation, Safety rules, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/infra/postgres/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/infra/postgres/README.md)
- **Title:** infra/postgres
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory defines the framework-side PostgreSQL integration boundaries: - bootstrap SQL for the local stack - base schema guidance
- **Key sections:** Purpose, Important subdirectory, Design rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/infra/postgres/initdb/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/infra/postgres/initdb/README.md)
- **Title:** infra/postgres/initdb
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Bootstrap SQL files for local development and framework-owned base schema setup.
- **Key sections:** Purpose, Key files, Usage notes, Safety rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/infra/prometheus/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/infra/prometheus/README.md)
- **Title:** infra/prometheus
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains Prometheus scrape configuration and alert rules for local development and observability validation.
- **Key sections:** Purpose, Contents, Scrape config, Alert rules, How to validate locally, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_address/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_address/README.md)
- **Title:** dibaso_address
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-12-08
- **Summary:** Resolves postal addresses to official reference ids: country providers, sources, import and a deterministic resolver. - **Street key** (`street.py`): `split_street_line` and the language-neutral `street_key`
- **Key sections:** Purpose, Configuration, Data and attribution, Dependencies, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_ai_runtime/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_ai_runtime/README.md)
- **Title:** dibaso_ai_runtime
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_ai_runtime` is the shared AI-provider runtime layer for the public framework. It provides: - provider abstraction
- **Key sections:** Purpose, Responsibilities, What this package does not do, Related docs, Testing, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_collaboration/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_collaboration/README.md)
- **Title:** dibaso_collaboration
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_collaboration` is the shared collaboration library for the Collaboration Foundation. It contains contracts, domain models, repository functions, authorization helpers, event wrappers, and service orchestration — consumed by `core_api` routes and `job_worker` jobs.
- **Key sections:** Purpose, Responsibilities, Key modules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_common/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_common/README.md)
- **Title:** dibaso_common
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_common` is the shared Python infrastructure library for the public framework.
- **Key sections:** Purpose, Responsibilities, Important sub-areas, Example, Related docs, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_common/src/dibaso_common/observability/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_common/src/dibaso_common/observability/README.md)
- **Title:** dibaso_common.observability
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This package contains the shared observability substrate used by dibaso backend services.
- **Key sections:** Purpose, Responsibilities, Design rule, Related docs, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_composition/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_composition/README.md)
- **Title:** dibaso_composition
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_composition` implements the **Core Composition Framework (CCF)** for the public repo.
- **Key sections:** Purpose, Responsibilities, Current scope, Key modules, Related docs, Event envelope integration
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_enterprise_core_client/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_enterprise_core_client/README.md)
- **Title:** dibaso_enterprise_core_client
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Canonical typed client for the **Enterprise Core** external service boundary. Applications use this client directly to communicate with the Enterprise Core RAG service — the `DIBASO_ENTERPRISE_CORE_BASE_URL` environment variable determines the target (real service,
- **Key sections:** Purpose, Classification, Routing model, Resilience, Usage, Related docs, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_enterprise_core_contracts/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_enterprise_core_contracts/README.md)
- **Title:** dibaso_enterprise_core_contracts
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Public typed contracts (Pydantic models) for the **Enterprise Core** external service boundary. These models define the data shapes exchanged between dibaso-core applications and the external ORPRA.AI Enterprise Core RAG service.
- **Key sections:** Purpose, Classification, What lives here, What does NOT live here, Usage, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_examples/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_examples/README.md)
- **Title:** dibaso_examples
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_examples` contains public, runnable example logic used to demonstrate how the framework is meant to be extended and consumed. This library is the **runtime home** for example domains — it provides the actual routers, metadata, and endpoints that power the example scenarios.
- **Key sections:** Purpose, Responsibilities, Typical contents, Public flagship workflow, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_query_catalog/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_query_catalog/README.md)
- **Title:** dibaso_query_catalog
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This library implements the core query catalog pipeline: - **Compiler** (`compiler.py`): Turns `QuerySpec` definitions into compiled `QueryContract` entries stored in `platform.query_catalog`. - **Repository** (`repository.py`): Async CRUD for `platform.query_catalog` and `platform.query_catalog_audit`.
- **Key sections:** Purpose, Dependencies, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_query_contracts/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_query_contracts/README.md)
- **Title:** dibaso_query_contracts
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This library defines the shared data contracts used across the query catalog pipeline: - **Enumerations**: `QueryClass`, `ProjectionMode`, `OwnerKind`, `BundleMode`, `ApprovalMethod`, `FieldClassification`, `VisibilityScope`, `MaskingPolicy` - **Catalog entries**: `ColumnCatalogEntry`, `RelationshipCatalogEntry`
- **Key sections:** Purpose, Usage, Dependencies, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_query_introspection/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_query_introspection/README.md)
- **Title:** dibaso_query_introspection
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This library scans metadata sources and produces `ColumnCatalogEntry` and `RelationshipCatalogEntry` objects: - **sqlalchemy_scan** (`sqlalchemy_scan.py`): Scans SQLAlchemy `MetaData` objects (framework + example), reads `Column.info` dicts, emits catalog entries. - **extension_scan** (`extension_scan.py`): Scans CCF extension snapshots for extension-owned columns and relationships.
- **Key sections:** Purpose, Dependencies, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_rust_bindings/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_rust_bindings/README.md)
- **Title:** dibaso_rust_bindings
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_rust_bindings` is the Python-facing binding layer for Rust code used by the framework.
- **Key sections:** Purpose, Responsibilities, Rules, Exposed surface (current), Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_testkit/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_testkit/README.md)
- **Title:** dibaso_testkit
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_testkit` provides testing helpers for isolated, deterministic integration and system tests.
- **Key sections:** Purpose, Responsibilities, Example uses, Related docs, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_ui_runtime/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_ui_runtime/README.md)
- **Title:** dibaso_ui_runtime
- **Audience:** ⚠ missing
- **Last reviewed:** ⚠ missing
- **Summary:** Framework-level generic entity UI runtime for the dibaso platform.
- **Purpose section:** ⚠ missing
- **Key sections:** Status, Public surface, Generic delete routes
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_workflows/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_workflows/README.md)
- **Title:** dibaso_workflows
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** production-ready native track (N0–N6, N9, N10 complete — see `_devel/130_native_vs_temporal.yaml`)
- **Purpose section:** ⚠ missing
- **Key sections:** TL;DR, Why another workflow engine?, Architecture at a glance, Module map, The deterministic zone (and why it matters), Status, outcome, and i18n — one source of truth, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/packages/dibaso-chat/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/packages/dibaso-chat/README.md)
- **Title:** @dibaso/chat
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Omnibar, chat-shell, and related UI primitives for dibaso.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/packages/dibaso-formatting/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/packages/dibaso-formatting/README.md)
- **Title:** @dibaso/formatting
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Safe formatting and presentation-rule helpers for list/card rendering.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/packages/dibaso-grid/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/packages/dibaso-grid/README.md)
- **Title:** @dibaso/grid
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Thin internal Svelte wrapper around AG Grid JavaScript core for list-heavy business views.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/packages/dibaso-ui-contracts/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/packages/dibaso-ui-contracts/README.md)
- **Title:** @dibaso/ui-contracts
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Shared frontend TypeScript/Zod contracts for entity schemas, list/card view metadata, omnibar results, formatting rules, and personalization state.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/packages/dibaso-ui-renderer/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/packages/dibaso-ui-renderer/README.md)
- **Title:** @dibaso/ui-renderer
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Metadata-driven card/detail rendering primitives for the dibaso UI shell.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/scripts/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/scripts/README.md)
- **Title:** scripts
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains operational helper scripts for local development, release packaging, artifact verification, lockfile checks, and convenience tooling.
- **Key sections:** Purpose, Important scripts, CI usage, Required preflight, Rule, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/scripts/skill_extractor/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/scripts/skill_extractor/README.md)
- **Title:** Skill Extractor Swarm
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Governed repository-analysis pipeline that extracts machine-readable agent skills (tools) from the dibaso-core codebase. Every extracted capability carries **implementation status**, **phase status**, **scope classification**, and **confidence** metadata — ensuring no hallucinated, stale, or unsafe tools are emitted.
- **Key sections:** Purpose, Architecture, Multi-catalog output, Quick start, CLI options, Examples, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/tests/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/tests/README.md)
- **Title:** Top-level tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Top-level test layout for the public framework. Tests are organized into a three-tier pyramid.
- **Key sections:** Purpose, Testing pyramid, Running tests, Phase sign-off relevance, Rules, Related docs, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/tests/fixtures/extensions/bad_destructive_migration/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/tests/fixtures/extensions/bad_destructive_migration/README.md)
- **Title:** Bad Destructive Migration Fixture
- **Audience:** ⚠ missing
- **Last reviewed:** ⚠ missing
- **Summary:** This fixture is intentionally unsafe. It is schema-valid so approval-denial tests can exercise the real extension approval path, but its migration attempts to drop `platform.tenant` and must be denied by deterministic admission before any human approval task is reachable.
- **Purpose section:** ⚠ missing
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/tests/integration/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/tests/integration/README.md)
- **Title:** Integration tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Integration tests that exercise APIs, DB flows, migrations, and service interactions in a controlled environment. These tests validate that components work correctly together and are critical for Phase 1 sign-off.
- **Key sections:** Purpose, What belongs here, Running, Milestone status, Rules, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/tests/load/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/tests/load/README.md)
- **Title:** Load tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Load, stress, and resilience validation for the framework. This area is currently scaffolding-heavy — it should grow as Phase 1 sign-off approaches.
- **Key sections:** Purpose, What belongs here, Current maturity, Running, Phase 1 sign-off relevance, Rules, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/tests/unit/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/tests/unit/README.md)
- **Title:** Unit tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Fast, isolated tests for pure functions, metadata merging, formatting, planning logic, and other deterministic behavior. Unit tests form the base of the testing pyramid and should run in seconds with no external dependencies.
- **Key sections:** Purpose, What belongs here, Running, Rules, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/wasm/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/wasm/README.md)
- **Title:** wasm
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory is the public placeholder for future **Wasm Skills runtime** work (Phase 4 of the roadmap).
- **Key sections:** Purpose, Current status, Planned scope (Phase 4), Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/README.md](.claude/worktrees/agent-ad4184c8cb980e966/README.md)
- **Title:** dibaso-core (Apache 2.0)
- **Audience:** Contributors, integrators, AI agents | **Last reviewed:** 2026-05-29
- **Last reviewed:** 2026-05-29
- **Summary:** dibaso-core is an open framework for building deterministic, agent-ready business applications. It provides metadata-driven UI, MCP-native tool surfaces, governed extension composition, and a fully self-hostable stack — so teams can ship business software that is safe to extend, safe for AI, and safe to run on-prem.
- **Key sections:** North Star, Try it, Run And Test Locally, Purpose, Why this exists, What makes it different, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/apps/agent_api/README.md](.claude/worktrees/agent-ad4184c8cb980e966/apps/agent_api/README.md)
- **Title:** agent_api
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `agent_api` hosts the public orchestration examples and safe AI-facing flows for the framework. It demonstrates how prompts become plans, previews, HITL states, and deterministic follow-up actions.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Demo endpoints, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/apps/agent_api/alembic/README.md](.claude/worktrees/agent-ad4184c8cb980e966/apps/agent_api/alembic/README.md)
- **Title:** agent_api Alembic migrations
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds the **service-owned Alembic migration stream** for `agent_api`.
- **Key sections:** Purpose, Rules, Typical commands, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/apps/core_api/README.md](.claude/worktrees/agent-ad4184c8cb980e966/apps/core_api/README.md)
- **Title:** core_api
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `core_api` is the deterministic backend surface for the public framework. It owns framework-level APIs, service-owned migrations, UI metadata/data endpoints, extension composition endpoints, and session bootstrap primitives.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Depends on, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/apps/core_api/alembic/README.md](.claude/worktrees/agent-ad4184c8cb980e966/apps/core_api/alembic/README.md)
- **Title:** core_api Alembic migrations
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds the **service-owned Alembic migration stream** for `core_api`.
- **Key sections:** Purpose, Migration layout, Rules, Typical commands, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/apps/edge_gateway/README.md](.claude/worktrees/agent-ad4184c8cb980e966/apps/edge_gateway/README.md)
- **Title:** edge_gateway
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `edge_gateway` is a **scaffold/placeholder** for the public edge/robotics integration surface. It is intended to demonstrate how an on-prem edge service would fit into the framework without putting proprietary adapters in the public repo.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Depends on, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/apps/enterprise_core_gateway/README.md](.claude/worktrees/agent-ad4184c8cb980e966/apps/enterprise_core_gateway/README.md)
- **Title:** enterprise_core_gateway
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `enterprise_core_gateway` is an **optional infrastructure-layer proxy/facade** for the external **ORPRA.AI Enterprise Core** RAG service. It delegates all operations to `EnterpriseCoreClient` — it does not implement any RAG logic itself.
- **Key sections:** Purpose, When to deploy the gateway, Routing model, Responsibilities, What this component does NOT own, Local usage, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/apps/enterprise_core_gateway/alembic/README.md](.claude/worktrees/agent-ad4184c8cb980e966/apps/enterprise_core_gateway/alembic/README.md)
- **Title:** enterprise_core_gateway Alembic migrations
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds the **service-owned Alembic migration stream** for `enterprise_core_gateway`.
- **Key sections:** Purpose, Rules, Typical commands, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/apps/job_worker/README.md](.claude/worktrees/agent-ad4184c8cb980e966/apps/job_worker/README.md)
- **Title:** job_worker
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `job_worker` is a **scaffold** for the framework-side background execution surface. It is the right place for scheduled jobs, long-running tasks, and maintenance work that should not run on synchronous API request paths.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Job contract, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/apps/mcp_server/README.md](.claude/worktrees/agent-ad4184c8cb980e966/apps/mcp_server/README.md)
- **Title:** mcp_server
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-12-08
- **Summary:** `mcp_server` exposes a Model Context Protocol (MCP) surface on top of dibaso backend capabilities so external AI tools and IDEs can talk to the framework through a standard interface.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Registered tools, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/apps/mocks/enterprise_core_mock/README.md](.claude/worktrees/agent-ad4184c8cb980e966/apps/mocks/enterprise_core_mock/README.md)
- **Title:** enterprise_core_mock
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Contract-compliant mock of the external **ORPRA.AI Enterprise Core** RAG service. This mock simulates the Enterprise Core API for local development and CI testing, returning deterministic responses that match the public contract DTOs.
- **Key sections:** Purpose, Classification, What this is, Endpoints, Error modes, Port, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/apps/ui_shell/README.md](.claude/worktrees/agent-ad4184c8cb980e966/apps/ui_shell/README.md)
- **Title:** ui_shell
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `ui_shell` is the public SvelteKit application shell that demonstrates the metadata-driven list/card UI model, omnibar behavior, session bootstrap, and dynamic routes for dibaso.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Collaboration UI components, Workflow UI pages, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/apps/ui_shell/tests/e2e/README.md](.claude/worktrees/agent-ad4184c8cb980e966/apps/ui_shell/tests/e2e/README.md)
- **Title:** UI end-to-end tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Playwright-based end-to-end coverage for the SvelteKit UI shell.
- **Key sections:** Purpose, What belongs here, Rules, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/compose/README.md](.claude/worktrees/agent-ad4184c8cb980e966/compose/README.md)
- **Title:** Local compose stack
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** The compose stack defines the complete local development environment. Services are organized into a **basic** (default) profile and a **full** profile.
- **Key sections:** Purpose, Validate first, Host prerequisites (even with Docker), Docker daemon socket and rootless setups, Building images on IPv6-only / restricted-DNS hosts, Profiles and modes, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/crates/README.md](.claude/worktrees/agent-ad4184c8cb980e966/crates/README.md)
- **Title:** Rust workspace
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the Rust workspace used for framework hot paths and Python bindings.
- **Key sections:** Purpose, Structure, Shipped Rust modules (PyO3 surface), Current phase relevance, Design rule, Building, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/crates/dibaso_rust_core/README.md](.claude/worktrees/agent-ad4184c8cb980e966/crates/dibaso_rust_core/README.md)
- **Title:** dibaso_rust_core
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_rust_core` holds pure Rust implementations for performance-sensitive or low-level framework functionality.
- **Key sections:** Purpose, Responsibilities, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/docker/python/README.md](.claude/worktrees/agent-ad4184c8cb980e966/docker/python/README.md)
- **Title:** docker/python
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains Python-runtime Docker build assets for the framework, including the optional free-threaded build path.
- **Key sections:** Purpose, Contents, When to use, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/docs/_archive/README.md](.claude/worktrees/agent-ad4184c8cb980e966/docs/_archive/README.md)
- **Title:** docs/_archive
- **Audience:** Contributors, maintainers, AI agents | **Last reviewed:** 2026-05-28
- **Last reviewed:** 2026-05-28
- **Summary:** Hold historical documents that are no longer the current source of truth, preserved for reference only.
- **Key sections:** Purpose, Convention, When to archive, Current source of truth, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/docs/agents/README.md](.claude/worktrees/agent-ad4184c8cb980e966/docs/agents/README.md)
- **Title:** docs/agents
- **Audience:** AI agents and humans supervising agent-driven changes
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the guidance programming agents need to extend or modify the framework safely.
- **Key sections:** Purpose, Start here, What lives here, Cross-cutting rules (all agents must follow), Rule, Related docs, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/docs/agents/checklists/README.md](.claude/worktrees/agent-ad4184c8cb980e966/docs/agents/checklists/README.md)
- **Title:** docs/agents/checklists
- **Audience:** AI agents and humans supervising automated work
- **Last reviewed:** 2026-05-28
- **Summary:** This directory stores machine-readable and human-readable checklists that guide safe changes across the repository.
- **Key sections:** Purpose, Typical checklist types, Current checklists, Usage rule, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/docs/agents/examples/README.md](.claude/worktrees/agent-ad4184c8cb980e966/docs/agents/examples/README.md)
- **Title:** docs/agents/examples
- **Audience:** AI agents and humans
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains example prompts and examples that show future agents how the framework is expected to be extended.
- **Key sections:** Purpose, Typical contents, Rule, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/docs/architecture/README.md](.claude/worktrees/agent-ad4184c8cb980e966/docs/architecture/README.md)
- **Title:** docs/architecture
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the architecture source-of-truth documents for the public framework.
- **Key sections:** Purpose, Key documents, How to use this directory, Related docs, Current milestone
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/docs/development/README.md](.claude/worktrees/agent-ad4184c8cb980e966/docs/development/README.md)
- **Title:** docs/development
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains development-focused documentation: guides, references, and setup instructions for contributors working on the framework.
- **Key sections:** Purpose, Current contents, Which docs are current vs historical, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/docs/examples/README.md](.claude/worktrees/agent-ad4184c8cb980e966/docs/examples/README.md)
- **Title:** docs/examples
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains narrative documentation for major public example domains and extension scenarios. It explains **what the examples demonstrate** and **how they relate to the framework's composition and extension model**.
- **Key sections:** Purpose, What counts as an example, Flagship examples, Phase 1 flagship workflow, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/docs/history/README.md](.claude/worktrees/agent-ad4184c8cb980e966/docs/history/README.md)
- **Title:** Historical Documentation
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory preserves historical milestone artifacts from completed phases. These documents are retained for audit and reference purposes but are **not** authoritative for current project status.
- **Key sections:** Purpose, Contents, Current status, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/docs/implementation/README.md](.claude/worktrees/agent-ad4184c8cb980e966/docs/implementation/README.md)
- **Title:** docs/implementation
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains implementation-level documents: plans, validation reports, and technical guides produced during specific development milestones.
- **Key sections:** Purpose, Important: some files are milestone-specific, Current contents, Archive convention, Current source of truth, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/docs/mcp/README.md](.claude/worktrees/agent-ad4184c8cb980e966/docs/mcp/README.md)
- **Title:** MCP Documentation
- **Audience:** developers, integrators, AI agents
- **Last reviewed:** 2026-11-23
- **Summary:** This directory documents the Model Context Protocol (MCP) surface exposed by the dibaso framework through `apps/mcp_server`.
- **Key sections:** Purpose, Contents, Quick reference, Machine-readable catalog, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/docs/testing/README.md](.claude/worktrees/agent-ad4184c8cb980e966/docs/testing/README.md)
- **Title:** docs/testing
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory documents the testing philosophy and test harness patterns of the framework.
- **Key sections:** Purpose, Focus areas, Related docs, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_bundle_extension/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_bundle_extension/README.md)
- **Title:** Customer bundle extension example
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains a bundle-style example showing how multiple customer-facing extensions can be composed together into a single deployable unit. Use this example to understand: - extension bundle shape and manifest structure
- **Key sections:** Purpose, What's included, Relationship to customer_master_data_pack, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_linkedin_extension/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_linkedin_extension/README.md)
- **Title:** Customer LinkedIn Profile Extension
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This extension adds a structured `linkedin_profile_url` field to customer contacts. It demonstrates: - a field extension with validation semantics
- **Key sections:** Purpose, Why this example exists, Related docs, Related folders
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_linkedin_extension/deployment/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_linkedin_extension/deployment/README.md)
- **Title:** customer_linkedin_extension/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **deployment artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_linkedin_extension/mcp/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_linkedin_extension/mcp/README.md)
- **Title:** customer_linkedin_extension/mcp
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **mcp artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_linkedin_extension/metadata/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_linkedin_extension/metadata/README.md)
- **Title:** customer_linkedin_extension/metadata
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **metadata artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_linkedin_extension/related_extensions/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_linkedin_extension/related_extensions/README.md)
- **Title:** customer_linkedin_extension/related_extensions
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **related_extensions artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_linkedin_extension/sql/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_linkedin_extension/sql/README.md)
- **Title:** customer_linkedin_extension/sql
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **sql artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_linkedin_extension/tests/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_linkedin_extension/tests/README.md)
- **Title:** customer_linkedin_extension/tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **tests artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_linkedin_extension/ui/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_linkedin_extension/ui/README.md)
- **Title:** customer_linkedin_extension/ui
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **ui artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_master_data_pack/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_master_data_pack/README.md)
- **Title:** customer-master-data-pack
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** A curated built-in bundle that composes the public master-data extensions shipped with the framework: - `customer-notes` - `customer-linkedin-profile`
- **Key sections:** Purpose, Intended usage, Activation notes, Documentation note, Contents, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_master_data_pack/deployment/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_master_data_pack/deployment/README.md)
- **Title:** customer_master_data_pack/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **deployment artifacts** for the `customer_master_data_pack` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_master_data_pack/seed/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_master_data_pack/seed/README.md)
- **Title:** Seed data for customer master data stewardship
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Deterministic seed data used by integration tests and demos of the flagship Customer Master Data Stewardship workflow.
- **Key sections:** Purpose, Contents, Ambiguity outcomes covered, Usage, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_master_data_stewardship/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_master_data_stewardship/README.md)
- **Title:** Customer Master Data Stewardship — Flagship Workflow
- **Audience:** Contributors, integrators, AI agents | **Last reviewed:** 2026-05-28
- **Last reviewed:** 2026-05-28
- **Summary:** This is the **primary public flagship workflow** for the dibaso-core framework. It exercises the full stack end-to-end — deterministic APIs, metadata-driven UI, MCP tools, agent routing, HITL ambiguity handling, evidence, and extensions — through a single coherent customer master-data stewardship story.
- **Key sections:** Purpose, What this directory contains, Why this is the flagship workflow, Quick start, Entry points, Ambiguity scenarios in seed data, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_notes_extension/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_notes_extension/README.md)
- **Title:** Customer Notes Extension Example
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This example shows how **dibaso-core** handles a natural-language schema change request safely: The example demonstrates five generated artifacts: 1. metadata patches
- **Key sections:** Purpose, Alembic migration, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_notes_extension/deployment/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_notes_extension/deployment/README.md)
- **Title:** customer_notes_extension/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **deployment artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_notes_extension/mcp/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_notes_extension/mcp/README.md)
- **Title:** customer_notes_extension/mcp
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **mcp artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_notes_extension/metadata/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_notes_extension/metadata/README.md)
- **Title:** customer_notes_extension/metadata
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **metadata artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_notes_extension/related_extensions/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_notes_extension/related_extensions/README.md)
- **Title:** customer_notes_extension/related_extensions
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **related_extensions artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_notes_extension/sql/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_notes_extension/sql/README.md)
- **Title:** customer_notes_extension/sql
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **sql artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_notes_extension/tests/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_notes_extension/tests/README.md)
- **Title:** customer_notes_extension/tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **tests artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_notes_extension/ui/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_notes_extension/ui/README.md)
- **Title:** customer_notes_extension/ui
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **ui artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_vendor_bank_accounts_extension/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_vendor_bank_accounts_extension/README.md)
- **Title:** Customer & Vendor Bank Accounts Extension
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This extension adds a **master-data aggregate** for bank accounts to the Universal Party Model. It supports: - multiple bank accounts per party
- **Key sections:** Purpose, Security posture, Delivery posture, Notes for contributors, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_vendor_bank_accounts_extension/deployment/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_vendor_bank_accounts_extension/deployment/README.md)
- **Title:** customer_vendor_bank_accounts_extension/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **deployment artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_vendor_bank_accounts_extension/mcp/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_vendor_bank_accounts_extension/mcp/README.md)
- **Title:** customer_vendor_bank_accounts_extension/mcp
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **mcp artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_vendor_bank_accounts_extension/metadata/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_vendor_bank_accounts_extension/metadata/README.md)
- **Title:** customer_vendor_bank_accounts_extension/metadata
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **metadata artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_vendor_bank_accounts_extension/security/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_vendor_bank_accounts_extension/security/README.md)
- **Title:** customer_vendor_bank_accounts_extension/security
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **security artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_vendor_bank_accounts_extension/sql/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_vendor_bank_accounts_extension/sql/README.md)
- **Title:** customer_vendor_bank_accounts_extension/sql
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **sql artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_vendor_bank_accounts_extension/tests/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_vendor_bank_accounts_extension/tests/README.md)
- **Title:** customer_vendor_bank_accounts_extension/tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **tests artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_vendor_bank_accounts_extension/ui/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/customer_vendor_bank_accounts_extension/ui/README.md)
- **Title:** customer_vendor_bank_accounts_extension/ui
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **ui artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/examples/workflows/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/workflows/README.md)
- **Title:** Workflow Examples
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Sample workflow definitions for the `dibaso_workflows` DSL. Each YAML file is valid against `WorkflowDefinitionDSL` and can be used as a starting point for your own workflows.
- **Purpose section:** ⚠ missing
- **Key sections:** Catalog, Validate a definition, Run a definition end-to-end (in-process), Test timer / retry behavior in microseconds, Replaying an existing run, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/infra/ai/README.md](.claude/worktrees/agent-ad4184c8cb980e966/infra/ai/README.md)
- **Title:** infra/ai
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds AI-related infrastructure configuration files for local and on-prem development — primarily model registry definitions used by the AI runtime layer.
- **Key sections:** Purpose, Contents, Configured providers, Current status, Relationship to AI runtime, Configuration precedence, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/infra/caddy/README.md](.claude/worktrees/agent-ad4184c8cb980e966/infra/caddy/README.md)
- **Title:** infra/caddy
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the Caddy reverse-proxy configuration and Dockerfile used for local HTTPS (dev-secure mode) in the compose stack.
- **Key sections:** Purpose, Contents, How local HTTPS / dev-secure mode uses these files, What not to edit casually, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/infra/garage/README.md](.claude/worktrees/agent-ad4184c8cb980e966/infra/garage/README.md)
- **Title:** infra/garage
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Garage (S3-compatible object storage) configuration for local and on-prem development. Garage serves as the framework's object-storage abstraction layer for artifacts, evidence, and reports.
- **Key sections:** Purpose, Key files, Role in framework, Current maturity, Runtime defaults (local compose), Automatic bootstrap in compose, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/infra/grafana/README.md](.claude/worktrees/agent-ad4184c8cb980e966/infra/grafana/README.md)
- **Title:** infra/grafana
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains Grafana dashboard definitions for the framework's local observability stack.
- **Key sections:** Purpose, Contents, How dashboards are provisioned, Relationship to observability plan, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/infra/keycloak/README.md](.claude/worktrees/agent-ad4184c8cb980e966/infra/keycloak/README.md)
- **Title:** infra/keycloak
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Reference Keycloak realm/bootstrap assets for local and on-prem development. This directory provides the identity provider configuration used by the compose stack.
- **Key sections:** Purpose, Key files, Realm export purpose, Local dev assumptions, Security warnings, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/infra/otel/README.md](.claude/worktrees/agent-ad4184c8cb980e966/infra/otel/README.md)
- **Title:** infra/otel
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** OpenTelemetry Collector configuration and observability-stack integration for local/on-prem development. The OTEL Collector is the central telemetry pipeline for the framework.
- **Key sections:** Purpose, Key files, OTEL Collector role, Trace / metric / log expectations, Validation, Safety rules, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/infra/postgres/README.md](.claude/worktrees/agent-ad4184c8cb980e966/infra/postgres/README.md)
- **Title:** infra/postgres
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory defines the framework-side PostgreSQL integration boundaries: - bootstrap SQL for the local stack - base schema guidance
- **Key sections:** Purpose, Important subdirectory, Design rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/infra/postgres/initdb/README.md](.claude/worktrees/agent-ad4184c8cb980e966/infra/postgres/initdb/README.md)
- **Title:** infra/postgres/initdb
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Bootstrap SQL files for local development and framework-owned base schema setup.
- **Key sections:** Purpose, Key files, Usage notes, Safety rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/infra/prometheus/README.md](.claude/worktrees/agent-ad4184c8cb980e966/infra/prometheus/README.md)
- **Title:** infra/prometheus
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains Prometheus scrape configuration and alert rules for local development and observability validation.
- **Key sections:** Purpose, Contents, Scrape config, Alert rules, How to validate locally, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_address/README.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_address/README.md)
- **Title:** dibaso_address
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-12-08
- **Summary:** Resolves postal addresses to official reference ids: country providers, sources, import and a deterministic resolver. - **Street key** (`street.py`): `split_street_line` and the language-neutral `street_key`
- **Key sections:** Purpose, Configuration, Data and attribution, Dependencies, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_ai_runtime/README.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_ai_runtime/README.md)
- **Title:** dibaso_ai_runtime
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_ai_runtime` is the shared AI-provider runtime layer for the public framework. It provides: - provider abstraction
- **Key sections:** Purpose, Responsibilities, What this package does not do, Related docs, Testing, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_collaboration/README.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_collaboration/README.md)
- **Title:** dibaso_collaboration
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_collaboration` is the shared collaboration library for the Collaboration Foundation. It contains contracts, domain models, repository functions, authorization helpers, event wrappers, and service orchestration — consumed by `core_api` routes and `job_worker` jobs.
- **Key sections:** Purpose, Responsibilities, Key modules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_common/README.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_common/README.md)
- **Title:** dibaso_common
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_common` is the shared Python infrastructure library for the public framework.
- **Key sections:** Purpose, Responsibilities, Important sub-areas, Example, Related docs, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_common/src/dibaso_common/observability/README.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_common/src/dibaso_common/observability/README.md)
- **Title:** dibaso_common.observability
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This package contains the shared observability substrate used by dibaso backend services.
- **Key sections:** Purpose, Responsibilities, Design rule, Related docs, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_composition/README.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_composition/README.md)
- **Title:** dibaso_composition
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_composition` implements the **Core Composition Framework (CCF)** for the public repo.
- **Key sections:** Purpose, Responsibilities, Current scope, Key modules, Related docs, Event envelope integration
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_enterprise_core_client/README.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_enterprise_core_client/README.md)
- **Title:** dibaso_enterprise_core_client
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Canonical typed client for the **Enterprise Core** external service boundary. Applications use this client directly to communicate with the Enterprise Core RAG service — the `DIBASO_ENTERPRISE_CORE_BASE_URL` environment variable determines the target (real service,
- **Key sections:** Purpose, Classification, Routing model, Resilience, Usage, Related docs, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_enterprise_core_contracts/README.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_enterprise_core_contracts/README.md)
- **Title:** dibaso_enterprise_core_contracts
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Public typed contracts (Pydantic models) for the **Enterprise Core** external service boundary. These models define the data shapes exchanged between dibaso-core applications and the external ORPRA.AI Enterprise Core RAG service.
- **Key sections:** Purpose, Classification, What lives here, What does NOT live here, Usage, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_examples/README.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_examples/README.md)
- **Title:** dibaso_examples
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_examples` contains public, runnable example logic used to demonstrate how the framework is meant to be extended and consumed. This library is the **runtime home** for example domains — it provides the actual routers, metadata, and endpoints that power the example scenarios.
- **Key sections:** Purpose, Responsibilities, Typical contents, Public flagship workflow, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_query_catalog/README.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_query_catalog/README.md)
- **Title:** dibaso_query_catalog
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This library implements the core query catalog pipeline: - **Compiler** (`compiler.py`): Turns `QuerySpec` definitions into compiled `QueryContract` entries stored in `platform.query_catalog`. - **Repository** (`repository.py`): Async CRUD for `platform.query_catalog` and `platform.query_catalog_audit`.
- **Key sections:** Purpose, Dependencies, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_query_contracts/README.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_query_contracts/README.md)
- **Title:** dibaso_query_contracts
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This library defines the shared data contracts used across the query catalog pipeline: - **Enumerations**: `QueryClass`, `ProjectionMode`, `OwnerKind`, `BundleMode`, `ApprovalMethod`, `FieldClassification`, `VisibilityScope`, `MaskingPolicy` - **Catalog entries**: `ColumnCatalogEntry`, `RelationshipCatalogEntry`
- **Key sections:** Purpose, Usage, Dependencies, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_query_introspection/README.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_query_introspection/README.md)
- **Title:** dibaso_query_introspection
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This library scans metadata sources and produces `ColumnCatalogEntry` and `RelationshipCatalogEntry` objects: - **sqlalchemy_scan** (`sqlalchemy_scan.py`): Scans SQLAlchemy `MetaData` objects (framework + example), reads `Column.info` dicts, emits catalog entries. - **extension_scan** (`extension_scan.py`): Scans CCF extension snapshots for extension-owned columns and relationships.
- **Key sections:** Purpose, Dependencies, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_rust_bindings/README.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_rust_bindings/README.md)
- **Title:** dibaso_rust_bindings
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_rust_bindings` is the Python-facing binding layer for Rust code used by the framework.
- **Key sections:** Purpose, Responsibilities, Rules, Exposed surface (current), Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_testkit/README.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_testkit/README.md)
- **Title:** dibaso_testkit
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_testkit` provides testing helpers for isolated, deterministic integration and system tests.
- **Key sections:** Purpose, Responsibilities, Example uses, Related docs, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_ui_runtime/README.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_ui_runtime/README.md)
- **Title:** dibaso_ui_runtime
- **Audience:** ⚠ missing
- **Last reviewed:** ⚠ missing
- **Summary:** Framework-level generic entity UI runtime for the dibaso platform.
- **Purpose section:** ⚠ missing
- **Key sections:** Status, Public surface, Generic delete routes
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_workflows/README.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_workflows/README.md)
- **Title:** dibaso_workflows
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** production-ready native track (N0–N6, N9, N10 complete — see `_devel/130_native_vs_temporal.yaml`)
- **Purpose section:** ⚠ missing
- **Key sections:** TL;DR, Why another workflow engine?, Architecture at a glance, Module map, The deterministic zone (and why it matters), Status, outcome, and i18n — one source of truth, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/packages/dibaso-chat/README.md](.claude/worktrees/agent-ad4184c8cb980e966/packages/dibaso-chat/README.md)
- **Title:** @dibaso/chat
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Omnibar, chat-shell, and related UI primitives for dibaso.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/packages/dibaso-formatting/README.md](.claude/worktrees/agent-ad4184c8cb980e966/packages/dibaso-formatting/README.md)
- **Title:** @dibaso/formatting
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Safe formatting and presentation-rule helpers for list/card rendering.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/packages/dibaso-grid/README.md](.claude/worktrees/agent-ad4184c8cb980e966/packages/dibaso-grid/README.md)
- **Title:** @dibaso/grid
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Thin internal Svelte wrapper around AG Grid JavaScript core for list-heavy business views.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/packages/dibaso-ui-contracts/README.md](.claude/worktrees/agent-ad4184c8cb980e966/packages/dibaso-ui-contracts/README.md)
- **Title:** @dibaso/ui-contracts
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Shared frontend TypeScript/Zod contracts for entity schemas, list/card view metadata, omnibar results, formatting rules, and personalization state.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/packages/dibaso-ui-renderer/README.md](.claude/worktrees/agent-ad4184c8cb980e966/packages/dibaso-ui-renderer/README.md)
- **Title:** @dibaso/ui-renderer
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Metadata-driven card/detail rendering primitives for the dibaso UI shell.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/scripts/README.md](.claude/worktrees/agent-ad4184c8cb980e966/scripts/README.md)
- **Title:** scripts
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains operational helper scripts for local development, release packaging, artifact verification, lockfile checks, and convenience tooling.
- **Key sections:** Purpose, Important scripts, CI usage, Required preflight, Rule, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/scripts/skill_extractor/README.md](.claude/worktrees/agent-ad4184c8cb980e966/scripts/skill_extractor/README.md)
- **Title:** Skill Extractor Swarm
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Governed repository-analysis pipeline that extracts machine-readable agent skills (tools) from the dibaso-core codebase. Every extracted capability carries **implementation status**, **phase status**, **scope classification**, and **confidence** metadata — ensuring no hallucinated, stale, or unsafe tools are emitted.
- **Key sections:** Purpose, Architecture, Multi-catalog output, Quick start, CLI options, Examples, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/tests/README.md](.claude/worktrees/agent-ad4184c8cb980e966/tests/README.md)
- **Title:** Top-level tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Top-level test layout for the public framework. Tests are organized into a three-tier pyramid.
- **Key sections:** Purpose, Testing pyramid, Running tests, Phase sign-off relevance, Rules, Related docs, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/tests/fixtures/extensions/bad_destructive_migration/README.md](.claude/worktrees/agent-ad4184c8cb980e966/tests/fixtures/extensions/bad_destructive_migration/README.md)
- **Title:** Bad Destructive Migration Fixture
- **Audience:** ⚠ missing
- **Last reviewed:** ⚠ missing
- **Summary:** This fixture is intentionally unsafe. It is schema-valid so approval-denial tests can exercise the real extension approval path, but its migration attempts to drop `platform.tenant` and must be denied by deterministic admission before any human approval task is reachable.
- **Purpose section:** ⚠ missing
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/tests/integration/README.md](.claude/worktrees/agent-ad4184c8cb980e966/tests/integration/README.md)
- **Title:** Integration tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Integration tests that exercise APIs, DB flows, migrations, and service interactions in a controlled environment. These tests validate that components work correctly together and are critical for Phase 1 sign-off.
- **Key sections:** Purpose, What belongs here, Running, Milestone status, Rules, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/tests/load/README.md](.claude/worktrees/agent-ad4184c8cb980e966/tests/load/README.md)
- **Title:** Load tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Load, stress, and resilience validation for the framework. This area is currently scaffolding-heavy — it should grow as Phase 1 sign-off approaches.
- **Key sections:** Purpose, What belongs here, Current maturity, Running, Phase 1 sign-off relevance, Rules, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/tests/unit/README.md](.claude/worktrees/agent-ad4184c8cb980e966/tests/unit/README.md)
- **Title:** Unit tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Fast, isolated tests for pure functions, metadata merging, formatting, planning logic, and other deterministic behavior. Unit tests form the base of the testing pyramid and should run in seconds with no external dependencies.
- **Key sections:** Purpose, What belongs here, Running, Rules, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/wasm/README.md](.claude/worktrees/agent-ad4184c8cb980e966/wasm/README.md)
- **Title:** wasm
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory is the public placeholder for future **Wasm Skills runtime** work (Phase 4 of the roadmap).
- **Key sections:** Purpose, Current status, Planned scope (Phase 4), Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/README.md)
- **Title:** dibaso-core (Apache 2.0)
- **Audience:** Contributors, integrators, AI agents | **Last reviewed:** 2026-05-29
- **Last reviewed:** 2026-05-29
- **Summary:** dibaso-core is an open framework for building deterministic, agent-ready business applications. It provides metadata-driven UI, MCP-native tool surfaces, governed extension composition, and a fully self-hostable stack — so teams can ship business software that is safe to extend, safe for AI, and safe to run on-prem.
- **Key sections:** North Star, Try it, Run And Test Locally, Purpose, Why this exists, What makes it different, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/apps/agent_api/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/apps/agent_api/README.md)
- **Title:** agent_api
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `agent_api` hosts the public orchestration examples and safe AI-facing flows for the framework. It demonstrates how prompts become plans, previews, HITL states, and deterministic follow-up actions.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Demo endpoints, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/apps/agent_api/alembic/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/apps/agent_api/alembic/README.md)
- **Title:** agent_api Alembic migrations
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds the **service-owned Alembic migration stream** for `agent_api`.
- **Key sections:** Purpose, Rules, Typical commands, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/apps/core_api/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/apps/core_api/README.md)
- **Title:** core_api
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `core_api` is the deterministic backend surface for the public framework. It owns framework-level APIs, service-owned migrations, UI metadata/data endpoints, extension composition endpoints, and session bootstrap primitives.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Depends on, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/apps/core_api/alembic/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/apps/core_api/alembic/README.md)
- **Title:** core_api Alembic migrations
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds the **service-owned Alembic migration stream** for `core_api`.
- **Key sections:** Purpose, Migration layout, Rules, Typical commands, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/apps/edge_gateway/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/apps/edge_gateway/README.md)
- **Title:** edge_gateway
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `edge_gateway` is a **scaffold/placeholder** for the public edge/robotics integration surface. It is intended to demonstrate how an on-prem edge service would fit into the framework without putting proprietary adapters in the public repo.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Depends on, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/apps/enterprise_core_gateway/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/apps/enterprise_core_gateway/README.md)
- **Title:** enterprise_core_gateway
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `enterprise_core_gateway` is an **optional infrastructure-layer proxy/facade** for the external **ORPRA.AI Enterprise Core** RAG service. It delegates all operations to `EnterpriseCoreClient` — it does not implement any RAG logic itself.
- **Key sections:** Purpose, When to deploy the gateway, Routing model, Responsibilities, What this component does NOT own, Local usage, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/apps/enterprise_core_gateway/alembic/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/apps/enterprise_core_gateway/alembic/README.md)
- **Title:** enterprise_core_gateway Alembic migrations
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds the **service-owned Alembic migration stream** for `enterprise_core_gateway`.
- **Key sections:** Purpose, Rules, Typical commands, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/apps/job_worker/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/apps/job_worker/README.md)
- **Title:** job_worker
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `job_worker` is a **scaffold** for the framework-side background execution surface. It is the right place for scheduled jobs, long-running tasks, and maintenance work that should not run on synchronous API request paths.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Job contract, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/apps/mcp_server/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/apps/mcp_server/README.md)
- **Title:** mcp_server
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-11-23
- **Summary:** `mcp_server` exposes a Model Context Protocol (MCP) surface on top of dibaso backend capabilities so external AI tools and IDEs can talk to the framework through a standard interface.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Key endpoints, Registered tools, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/apps/mocks/enterprise_core_mock/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/apps/mocks/enterprise_core_mock/README.md)
- **Title:** enterprise_core_mock
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Contract-compliant mock of the external **ORPRA.AI Enterprise Core** RAG service. This mock simulates the Enterprise Core API for local development and CI testing, returning deterministic responses that match the public contract DTOs.
- **Key sections:** Purpose, Classification, What this is, Endpoints, Error modes, Port, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/apps/ui_shell/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/apps/ui_shell/README.md)
- **Title:** ui_shell
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `ui_shell` is the public SvelteKit application shell that demonstrates the metadata-driven list/card UI model, omnibar behavior, session bootstrap, and dynamic routes for dibaso.
- **Key sections:** Purpose, Responsibilities, What this component does not own, Local usage, Collaboration UI components, Workflow UI pages, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/apps/ui_shell/tests/e2e/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/apps/ui_shell/tests/e2e/README.md)
- **Title:** UI end-to-end tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Playwright-based end-to-end coverage for the SvelteKit UI shell.
- **Key sections:** Purpose, What belongs here, Rules, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/compose/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/compose/README.md)
- **Title:** Local compose stack
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** The compose stack defines the complete local development environment. Services are organized into a **basic** (default) profile and a **full** profile.
- **Key sections:** Purpose, Validate first, Host prerequisites (even with Docker), Docker daemon socket and rootless setups, Building images on IPv6-only / restricted-DNS hosts, Profiles and modes, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/crates/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/crates/README.md)
- **Title:** Rust workspace
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the Rust workspace used for framework hot paths and Python bindings.
- **Key sections:** Purpose, Structure, Shipped Rust modules (PyO3 surface), Current phase relevance, Design rule, Building, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/crates/dibaso_rust_core/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/crates/dibaso_rust_core/README.md)
- **Title:** dibaso_rust_core
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_rust_core` holds pure Rust implementations for performance-sensitive or low-level framework functionality.
- **Key sections:** Purpose, Responsibilities, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/docker/python/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/docker/python/README.md)
- **Title:** docker/python
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains Python-runtime Docker build assets for the framework, including the optional free-threaded build path.
- **Key sections:** Purpose, Contents, When to use, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/docs/_archive/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/docs/_archive/README.md)
- **Title:** docs/_archive
- **Audience:** Contributors, maintainers, AI agents | **Last reviewed:** 2026-05-28
- **Last reviewed:** 2026-05-28
- **Summary:** Hold historical documents that are no longer the current source of truth, preserved for reference only.
- **Key sections:** Purpose, Convention, When to archive, Current source of truth, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/docs/agents/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/docs/agents/README.md)
- **Title:** docs/agents
- **Audience:** AI agents and humans supervising agent-driven changes
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the guidance programming agents need to extend or modify the framework safely.
- **Key sections:** Purpose, Start here, What lives here, Cross-cutting rules (all agents must follow), Rule, Related docs, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/docs/agents/checklists/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/docs/agents/checklists/README.md)
- **Title:** docs/agents/checklists
- **Audience:** AI agents and humans supervising automated work
- **Last reviewed:** 2026-05-28
- **Summary:** This directory stores machine-readable and human-readable checklists that guide safe changes across the repository.
- **Key sections:** Purpose, Typical checklist types, Current checklists, Usage rule, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/docs/agents/examples/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/docs/agents/examples/README.md)
- **Title:** docs/agents/examples
- **Audience:** AI agents and humans
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains example prompts and examples that show future agents how the framework is expected to be extended.
- **Key sections:** Purpose, Typical contents, Rule, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/docs/architecture/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/docs/architecture/README.md)
- **Title:** docs/architecture
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the architecture source-of-truth documents for the public framework.
- **Key sections:** Purpose, Key documents, How to use this directory, Related docs, Current milestone
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/docs/development/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/docs/development/README.md)
- **Title:** docs/development
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains development-focused documentation: guides, references, and setup instructions for contributors working on the framework.
- **Key sections:** Purpose, Current contents, Which docs are current vs historical, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/docs/examples/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/docs/examples/README.md)
- **Title:** docs/examples
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains narrative documentation for major public example domains and extension scenarios. It explains **what the examples demonstrate** and **how they relate to the framework's composition and extension model**.
- **Key sections:** Purpose, What counts as an example, Flagship examples, Phase 1 flagship workflow, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/docs/history/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/docs/history/README.md)
- **Title:** Historical Documentation
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory preserves historical milestone artifacts from completed phases. These documents are retained for audit and reference purposes but are **not** authoritative for current project status.
- **Key sections:** Purpose, Contents, Current status, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/docs/implementation/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/docs/implementation/README.md)
- **Title:** docs/implementation
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains implementation-level documents: plans, validation reports, and technical guides produced during specific development milestones.
- **Key sections:** Purpose, Important: some files are milestone-specific, Current contents, Archive convention, Current source of truth, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/docs/mcp/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/docs/mcp/README.md)
- **Title:** MCP Documentation
- **Audience:** developers, integrators, AI agents
- **Last reviewed:** 2026-11-23
- **Summary:** This directory documents the Model Context Protocol (MCP) surface exposed by the dibaso framework through `apps/mcp_server`.
- **Key sections:** Purpose, Contents, Quick reference, Machine-readable catalog, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/docs/testing/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/docs/testing/README.md)
- **Title:** docs/testing
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory documents the testing philosophy and test harness patterns of the framework.
- **Key sections:** Purpose, Focus areas, Related docs, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_bundle_extension/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_bundle_extension/README.md)
- **Title:** Customer bundle extension example
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains a bundle-style example showing how multiple customer-facing extensions can be composed together into a single deployable unit. Use this example to understand: - extension bundle shape and manifest structure
- **Key sections:** Purpose, What's included, Relationship to customer_master_data_pack, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_linkedin_extension/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_linkedin_extension/README.md)
- **Title:** Customer LinkedIn Profile Extension
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This extension adds a structured `linkedin_profile_url` field to customer contacts. It demonstrates: - a field extension with validation semantics
- **Key sections:** Purpose, Why this example exists, Related docs, Related folders
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_linkedin_extension/deployment/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_linkedin_extension/deployment/README.md)
- **Title:** customer_linkedin_extension/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **deployment artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_linkedin_extension/mcp/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_linkedin_extension/mcp/README.md)
- **Title:** customer_linkedin_extension/mcp
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **mcp artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_linkedin_extension/metadata/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_linkedin_extension/metadata/README.md)
- **Title:** customer_linkedin_extension/metadata
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **metadata artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_linkedin_extension/related_extensions/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_linkedin_extension/related_extensions/README.md)
- **Title:** customer_linkedin_extension/related_extensions
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **related_extensions artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_linkedin_extension/sql/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_linkedin_extension/sql/README.md)
- **Title:** customer_linkedin_extension/sql
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **sql artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_linkedin_extension/tests/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_linkedin_extension/tests/README.md)
- **Title:** customer_linkedin_extension/tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **tests artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_linkedin_extension/ui/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_linkedin_extension/ui/README.md)
- **Title:** customer_linkedin_extension/ui
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **ui artifacts** for the `customer_linkedin_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_master_data_pack/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_master_data_pack/README.md)
- **Title:** customer-master-data-pack
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** A curated built-in bundle that composes the public master-data extensions shipped with the framework: - `customer-notes` - `customer-linkedin-profile`
- **Key sections:** Purpose, Intended usage, Activation notes, Documentation note, Contents, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_master_data_pack/deployment/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_master_data_pack/deployment/README.md)
- **Title:** customer_master_data_pack/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **deployment artifacts** for the `customer_master_data_pack` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_master_data_pack/seed/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_master_data_pack/seed/README.md)
- **Title:** Seed data for customer master data stewardship
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Deterministic seed data used by integration tests and demos of the flagship Customer Master Data Stewardship workflow.
- **Key sections:** Purpose, Contents, Ambiguity outcomes covered, Usage, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_master_data_stewardship/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_master_data_stewardship/README.md)
- **Title:** Customer Master Data Stewardship — Flagship Workflow
- **Audience:** Contributors, integrators, AI agents | **Last reviewed:** 2026-05-28
- **Last reviewed:** 2026-05-28
- **Summary:** This is the **primary public flagship workflow** for the dibaso-core framework. It exercises the full stack end-to-end — deterministic APIs, metadata-driven UI, MCP tools, agent routing, HITL ambiguity handling, evidence, and extensions — through a single coherent customer master-data stewardship story.
- **Key sections:** Purpose, What this directory contains, Why this is the flagship workflow, Quick start, Entry points, Ambiguity scenarios in seed data, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_notes_extension/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_notes_extension/README.md)
- **Title:** Customer Notes Extension Example
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This example shows how **dibaso-core** handles a natural-language schema change request safely: The example demonstrates five generated artifacts: 1. metadata patches
- **Key sections:** Purpose, Alembic migration, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_notes_extension/deployment/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_notes_extension/deployment/README.md)
- **Title:** customer_notes_extension/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **deployment artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_notes_extension/mcp/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_notes_extension/mcp/README.md)
- **Title:** customer_notes_extension/mcp
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **mcp artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_notes_extension/metadata/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_notes_extension/metadata/README.md)
- **Title:** customer_notes_extension/metadata
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **metadata artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_notes_extension/related_extensions/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_notes_extension/related_extensions/README.md)
- **Title:** customer_notes_extension/related_extensions
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **related_extensions artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_notes_extension/sql/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_notes_extension/sql/README.md)
- **Title:** customer_notes_extension/sql
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **sql artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_notes_extension/tests/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_notes_extension/tests/README.md)
- **Title:** customer_notes_extension/tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **tests artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_notes_extension/ui/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_notes_extension/ui/README.md)
- **Title:** customer_notes_extension/ui
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **ui artifacts** for the `customer_notes_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_vendor_bank_accounts_extension/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_vendor_bank_accounts_extension/README.md)
- **Title:** Customer & Vendor Bank Accounts Extension
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This extension adds a **master-data aggregate** for bank accounts to the Universal Party Model. It supports: - multiple bank accounts per party
- **Key sections:** Purpose, Security posture, Delivery posture, Notes for contributors, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_vendor_bank_accounts_extension/deployment/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_vendor_bank_accounts_extension/deployment/README.md)
- **Title:** customer_vendor_bank_accounts_extension/deployment
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **deployment artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_vendor_bank_accounts_extension/mcp/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_vendor_bank_accounts_extension/mcp/README.md)
- **Title:** customer_vendor_bank_accounts_extension/mcp
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **mcp artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_vendor_bank_accounts_extension/metadata/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_vendor_bank_accounts_extension/metadata/README.md)
- **Title:** customer_vendor_bank_accounts_extension/metadata
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **metadata artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_vendor_bank_accounts_extension/security/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_vendor_bank_accounts_extension/security/README.md)
- **Title:** customer_vendor_bank_accounts_extension/security
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **security artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_vendor_bank_accounts_extension/sql/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_vendor_bank_accounts_extension/sql/README.md)
- **Title:** customer_vendor_bank_accounts_extension/sql
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **sql artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_vendor_bank_accounts_extension/tests/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_vendor_bank_accounts_extension/tests/README.md)
- **Title:** customer_vendor_bank_accounts_extension/tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **tests artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_vendor_bank_accounts_extension/ui/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/customer_vendor_bank_accounts_extension/ui/README.md)
- **Title:** customer_vendor_bank_accounts_extension/ui
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This folder contains the **ui artifacts** for the `customer_vendor_bank_accounts_extension` example package.
- **Key sections:** Purpose, What belongs here, How to review changes, Rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/examples/workflows/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/workflows/README.md)
- **Title:** Workflow Examples
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Sample workflow definitions for the `dibaso_workflows` DSL. Each YAML file is valid against `WorkflowDefinitionDSL` and can be used as a starting point for your own workflows.
- **Purpose section:** ⚠ missing
- **Key sections:** Catalog, Validate a definition, Run a definition end-to-end (in-process), Test timer / retry behavior in microseconds, Replaying an existing run, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/infra/ai/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/infra/ai/README.md)
- **Title:** infra/ai
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory holds AI-related infrastructure configuration files for local and on-prem development — primarily model registry definitions used by the AI runtime layer.
- **Key sections:** Purpose, Contents, Configured providers, Current status, Relationship to AI runtime, Configuration precedence, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/infra/caddy/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/infra/caddy/README.md)
- **Title:** infra/caddy
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains the Caddy reverse-proxy configuration and Dockerfile used for local HTTPS (dev-secure mode) in the compose stack.
- **Key sections:** Purpose, Contents, How local HTTPS / dev-secure mode uses these files, What not to edit casually, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/infra/garage/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/infra/garage/README.md)
- **Title:** infra/garage
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Garage (S3-compatible object storage) configuration for local and on-prem development. Garage serves as the framework's object-storage abstraction layer for artifacts, evidence, and reports.
- **Key sections:** Purpose, Key files, Role in framework, Current maturity, Runtime defaults (local compose), Automatic bootstrap in compose, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/infra/grafana/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/infra/grafana/README.md)
- **Title:** infra/grafana
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains Grafana dashboard definitions for the framework's local observability stack.
- **Key sections:** Purpose, Contents, How dashboards are provisioned, Relationship to observability plan, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/infra/keycloak/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/infra/keycloak/README.md)
- **Title:** infra/keycloak
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Reference Keycloak realm/bootstrap assets for local and on-prem development. This directory provides the identity provider configuration used by the compose stack.
- **Key sections:** Purpose, Key files, Realm export purpose, Local dev assumptions, Security warnings, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/infra/otel/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/infra/otel/README.md)
- **Title:** infra/otel
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** OpenTelemetry Collector configuration and observability-stack integration for local/on-prem development. The OTEL Collector is the central telemetry pipeline for the framework.
- **Key sections:** Purpose, Key files, OTEL Collector role, Trace / metric / log expectations, Validation, Safety rules, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/infra/postgres/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/infra/postgres/README.md)
- **Title:** infra/postgres
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory defines the framework-side PostgreSQL integration boundaries: - bootstrap SQL for the local stack - base schema guidance
- **Key sections:** Purpose, Important subdirectory, Design rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/infra/postgres/initdb/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/infra/postgres/initdb/README.md)
- **Title:** infra/postgres/initdb
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Bootstrap SQL files for local development and framework-owned base schema setup.
- **Key sections:** Purpose, Key files, Usage notes, Safety rules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/infra/prometheus/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/infra/prometheus/README.md)
- **Title:** infra/prometheus
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains Prometheus scrape configuration and alert rules for local development and observability validation.
- **Key sections:** Purpose, Contents, Scrape config, Alert rules, How to validate locally, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_address/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_address/README.md)
- **Title:** dibaso_address
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-12-08
- **Summary:** Resolves postal addresses to official reference ids: country providers, sources, import and a deterministic resolver. - **Street key** (`street.py`): `split_street_line` and the language-neutral `street_key`
- **Key sections:** Purpose, Configuration, Data and attribution, Dependencies, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_ai_runtime/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_ai_runtime/README.md)
- **Title:** dibaso_ai_runtime
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_ai_runtime` is the shared AI-provider runtime layer for the public framework. It provides: - provider abstraction
- **Key sections:** Purpose, Responsibilities, What this package does not do, Related docs, Testing, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_collaboration/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_collaboration/README.md)
- **Title:** dibaso_collaboration
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_collaboration` is the shared collaboration library for the Collaboration Foundation. It contains contracts, domain models, repository functions, authorization helpers, event wrappers, and service orchestration — consumed by `core_api` routes and `job_worker` jobs.
- **Key sections:** Purpose, Responsibilities, Key modules, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_common/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_common/README.md)
- **Title:** dibaso_common
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_common` is the shared Python infrastructure library for the public framework.
- **Key sections:** Purpose, Responsibilities, Important sub-areas, Example, Related docs, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_common/src/dibaso_common/observability/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_common/src/dibaso_common/observability/README.md)
- **Title:** dibaso_common.observability
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This package contains the shared observability substrate used by dibaso backend services.
- **Key sections:** Purpose, Responsibilities, Design rule, Related docs, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_composition/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_composition/README.md)
- **Title:** dibaso_composition
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_composition` implements the **Core Composition Framework (CCF)** for the public repo.
- **Key sections:** Purpose, Responsibilities, Current scope, Key modules, Related docs, Event envelope integration
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_enterprise_core_client/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_enterprise_core_client/README.md)
- **Title:** dibaso_enterprise_core_client
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Canonical typed client for the **Enterprise Core** external service boundary. Applications use this client directly to communicate with the Enterprise Core RAG service — the `DIBASO_ENTERPRISE_CORE_BASE_URL` environment variable determines the target (real service,
- **Key sections:** Purpose, Classification, Routing model, Resilience, Usage, Related docs, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_enterprise_core_contracts/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_enterprise_core_contracts/README.md)
- **Title:** dibaso_enterprise_core_contracts
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Public typed contracts (Pydantic models) for the **Enterprise Core** external service boundary. These models define the data shapes exchanged between dibaso-core applications and the external ORPRA.AI Enterprise Core RAG service.
- **Key sections:** Purpose, Classification, What lives here, What does NOT live here, Usage, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_examples/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_examples/README.md)
- **Title:** dibaso_examples
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_examples` contains public, runnable example logic used to demonstrate how the framework is meant to be extended and consumed. This library is the **runtime home** for example domains — it provides the actual routers, metadata, and endpoints that power the example scenarios.
- **Key sections:** Purpose, Responsibilities, Typical contents, Public flagship workflow, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_query_catalog/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_query_catalog/README.md)
- **Title:** dibaso_query_catalog
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This library implements the core query catalog pipeline: - **Compiler** (`compiler.py`): Turns `QuerySpec` definitions into compiled `QueryContract` entries stored in `platform.query_catalog`. - **Repository** (`repository.py`): Async CRUD for `platform.query_catalog` and `platform.query_catalog_audit`.
- **Key sections:** Purpose, Dependencies, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_query_contracts/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_query_contracts/README.md)
- **Title:** dibaso_query_contracts
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This library defines the shared data contracts used across the query catalog pipeline: - **Enumerations**: `QueryClass`, `ProjectionMode`, `OwnerKind`, `BundleMode`, `ApprovalMethod`, `FieldClassification`, `VisibilityScope`, `MaskingPolicy` - **Catalog entries**: `ColumnCatalogEntry`, `RelationshipCatalogEntry`
- **Key sections:** Purpose, Usage, Dependencies, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_query_introspection/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_query_introspection/README.md)
- **Title:** dibaso_query_introspection
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This library scans metadata sources and produces `ColumnCatalogEntry` and `RelationshipCatalogEntry` objects: - **sqlalchemy_scan** (`sqlalchemy_scan.py`): Scans SQLAlchemy `MetaData` objects (framework + example), reads `Column.info` dicts, emits catalog entries. - **extension_scan** (`extension_scan.py`): Scans CCF extension snapshots for extension-owned columns and relationships.
- **Key sections:** Purpose, Dependencies, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_rust_bindings/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_rust_bindings/README.md)
- **Title:** dibaso_rust_bindings
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_rust_bindings` is the Python-facing binding layer for Rust code used by the framework.
- **Key sections:** Purpose, Responsibilities, Rules, Exposed surface (current), Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_testkit/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_testkit/README.md)
- **Title:** dibaso_testkit
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** `dibaso_testkit` provides testing helpers for isolated, deterministic integration and system tests.
- **Key sections:** Purpose, Responsibilities, Example uses, Related docs, Milestone status
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_ui_runtime/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_ui_runtime/README.md)
- **Title:** dibaso_ui_runtime
- **Audience:** ⚠ missing
- **Last reviewed:** ⚠ missing
- **Summary:** Framework-level generic entity UI runtime for the dibaso platform.
- **Purpose section:** ⚠ missing
- **Key sections:** Status, Public surface, Generic delete routes
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_workflows/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_workflows/README.md)
- **Title:** dibaso_workflows
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** production-ready native track (N0–N6, N9, N10 complete — see `_devel/130_native_vs_temporal.yaml`)
- **Purpose section:** ⚠ missing
- **Key sections:** TL;DR, Why another workflow engine?, Architecture at a glance, Module map, The deterministic zone (and why it matters), Status, outcome, and i18n — one source of truth, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/packages/dibaso-chat/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/packages/dibaso-chat/README.md)
- **Title:** @dibaso/chat
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Omnibar, chat-shell, and related UI primitives for dibaso.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/packages/dibaso-formatting/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/packages/dibaso-formatting/README.md)
- **Title:** @dibaso/formatting
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Safe formatting and presentation-rule helpers for list/card rendering.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/packages/dibaso-grid/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/packages/dibaso-grid/README.md)
- **Title:** @dibaso/grid
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Thin internal Svelte wrapper around AG Grid JavaScript core for list-heavy business views.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/packages/dibaso-ui-contracts/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/packages/dibaso-ui-contracts/README.md)
- **Title:** @dibaso/ui-contracts
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Shared frontend TypeScript/Zod contracts for entity schemas, list/card view metadata, omnibar results, formatting rules, and personalization state.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/packages/dibaso-ui-renderer/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/packages/dibaso-ui-renderer/README.md)
- **Title:** @dibaso/ui-renderer
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Metadata-driven card/detail rendering primitives for the dibaso UI shell.
- **Key sections:** Purpose, Responsibilities, Public surface, What not to do here, Development notes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/scripts/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/scripts/README.md)
- **Title:** scripts
- **Audience:** operators, developers, and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory contains operational helper scripts for local development, release packaging, artifact verification, lockfile checks, and convenience tooling.
- **Key sections:** Purpose, Important scripts, CI usage, Required preflight, Rule, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/scripts/skill_extractor/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/scripts/skill_extractor/README.md)
- **Title:** Skill Extractor Swarm
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Governed repository-analysis pipeline that extracts machine-readable agent skills (tools) from the dibaso-core codebase. Every extracted capability carries **implementation status**, **phase status**, **scope classification**, and **confidence** metadata — ensuring no hallucinated, stale, or unsafe tools are emitted.
- **Key sections:** Purpose, Architecture, Multi-catalog output, Quick start, CLI options, Examples, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/tests/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/tests/README.md)
- **Title:** Top-level tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Top-level test layout for the public framework. Tests are organized into a three-tier pyramid.
- **Key sections:** Purpose, Testing pyramid, Running tests, Phase sign-off relevance, Rules, Related docs, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/tests/fixtures/extensions/bad_destructive_migration/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/tests/fixtures/extensions/bad_destructive_migration/README.md)
- **Title:** Bad Destructive Migration Fixture
- **Audience:** ⚠ missing
- **Last reviewed:** ⚠ missing
- **Summary:** This fixture is intentionally unsafe. It is schema-valid so approval-denial tests can exercise the real extension approval path, but its migration attempts to drop `platform.tenant` and must be denied by deterministic admission before any human approval task is reachable.
- **Purpose section:** ⚠ missing
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/tests/integration/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/tests/integration/README.md)
- **Title:** Integration tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Integration tests that exercise APIs, DB flows, migrations, and service interactions in a controlled environment. These tests validate that components work correctly together and are critical for Phase 1 sign-off.
- **Key sections:** Purpose, What belongs here, Running, Milestone status, Rules, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/tests/load/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/tests/load/README.md)
- **Title:** Load tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Load, stress, and resilience validation for the framework. This area is currently scaffolding-heavy — it should grow as Phase 1 sign-off approaches.
- **Key sections:** Purpose, What belongs here, Current maturity, Running, Phase 1 sign-off relevance, Rules, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/tests/unit/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/tests/unit/README.md)
- **Title:** Unit tests
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** Fast, isolated tests for pure functions, metadata merging, formatting, planning logic, and other deterministic behavior. Unit tests form the base of the testing pyramid and should run in seconds with no external dependencies.
- **Key sections:** Purpose, What belongs here, Running, Rules, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/wasm/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/wasm/README.md)
- **Title:** wasm
- **Audience:** humans and AI agents
- **Last reviewed:** 2026-05-28
- **Summary:** This directory is the public placeholder for future **Wasm Skills runtime** work (Phase 4 of the roadmap).
- **Key sections:** Purpose, Current status, Planned scope (Phase 4), Related docs
- **Use this file for:** documentation for this repository area

## Metadata compliance

**28 file(s)** are missing one or more recommended metadata fields:

| File | Missing |
|------|--------|
| [.claude/worktrees/agent-a2fe4e06e95ef1503/examples/workflows/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/examples/workflows/README.md) | Purpose section |
| [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_ui_runtime/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_ui_runtime/README.md) | Audience, Last reviewed, Purpose section, Related docs / See also |
| [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_workflows/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_workflows/README.md) | Purpose section |
| [.claude/worktrees/agent-a2fe4e06e95ef1503/tests/fixtures/extensions/bad_destructive_migration/README.md](.claude/worktrees/agent-a2fe4e06e95ef1503/tests/fixtures/extensions/bad_destructive_migration/README.md) | Audience, Last reviewed, Purpose section, Related docs / See also |
| [.claude/worktrees/agent-a78141bd1fd24bd48/examples/workflows/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/examples/workflows/README.md) | Purpose section |
| [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_ui_runtime/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_ui_runtime/README.md) | Audience, Last reviewed, Purpose section, Related docs / See also |
| [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_workflows/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_workflows/README.md) | Purpose section |
| [.claude/worktrees/agent-a78141bd1fd24bd48/tests/fixtures/extensions/bad_destructive_migration/README.md](.claude/worktrees/agent-a78141bd1fd24bd48/tests/fixtures/extensions/bad_destructive_migration/README.md) | Audience, Last reviewed, Purpose section, Related docs / See also |
| [.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/workflows/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/examples/workflows/README.md) | Purpose section |
| [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_ui_runtime/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_ui_runtime/README.md) | Audience, Last reviewed, Purpose section, Related docs / See also |
| [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_workflows/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_workflows/README.md) | Purpose section |
| [.claude/worktrees/agent-a7e70c7f7f22d5c25/tests/fixtures/extensions/bad_destructive_migration/README.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/tests/fixtures/extensions/bad_destructive_migration/README.md) | Audience, Last reviewed, Purpose section, Related docs / See also |
| [.claude/worktrees/agent-a8bb81e84adc3df83/examples/workflows/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/examples/workflows/README.md) | Purpose section |
| [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_ui_runtime/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_ui_runtime/README.md) | Audience, Last reviewed, Purpose section, Related docs / See also |
| [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_workflows/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_workflows/README.md) | Purpose section |
| [.claude/worktrees/agent-a8bb81e84adc3df83/tests/fixtures/extensions/bad_destructive_migration/README.md](.claude/worktrees/agent-a8bb81e84adc3df83/tests/fixtures/extensions/bad_destructive_migration/README.md) | Audience, Last reviewed, Purpose section, Related docs / See also |
| [.claude/worktrees/agent-ad4184c8cb980e966/examples/workflows/README.md](.claude/worktrees/agent-ad4184c8cb980e966/examples/workflows/README.md) | Purpose section |
| [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_ui_runtime/README.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_ui_runtime/README.md) | Audience, Last reviewed, Purpose section, Related docs / See also |
| [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_workflows/README.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_workflows/README.md) | Purpose section |
| [.claude/worktrees/agent-ad4184c8cb980e966/tests/fixtures/extensions/bad_destructive_migration/README.md](.claude/worktrees/agent-ad4184c8cb980e966/tests/fixtures/extensions/bad_destructive_migration/README.md) | Audience, Last reviewed, Purpose section, Related docs / See also |
| [.claude/worktrees/agent-ae6ad557068ead3c3/examples/workflows/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/examples/workflows/README.md) | Purpose section |
| [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_ui_runtime/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_ui_runtime/README.md) | Audience, Last reviewed, Purpose section, Related docs / See also |
| [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_workflows/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_workflows/README.md) | Purpose section |
| [.claude/worktrees/agent-ae6ad557068ead3c3/tests/fixtures/extensions/bad_destructive_migration/README.md](.claude/worktrees/agent-ae6ad557068ead3c3/tests/fixtures/extensions/bad_destructive_migration/README.md) | Audience, Last reviewed, Purpose section, Related docs / See also |
| [examples/workflows/README.md](examples/workflows/README.md) | Purpose section |
| [libs/dibaso_ui_runtime/README.md](libs/dibaso_ui_runtime/README.md) | Audience, Last reviewed, Purpose section, Related docs / See also |
| [libs/dibaso_workflows/README.md](libs/dibaso_workflows/README.md) | Purpose section |
| [tests/fixtures/extensions/bad_destructive_migration/README.md](tests/fixtures/extensions/bad_destructive_migration/README.md) | Audience, Last reviewed, Purpose section, Related docs / See also |

## Suggested automation

1. Add this script as `scripts/generate_readme_index.py`.
2. Check the generated output into the repository root as `README_INDEX.md`.
3. Run it from a `pre-commit` hook so changes are caught before review.
4. Run it again in CI and fail if `git diff --exit-code` shows the index is stale.
5. If you later publish docs with MkDocs, add the generated index to your navigation so it is discoverable from the docs homepage.
