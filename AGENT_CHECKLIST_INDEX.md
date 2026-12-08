# AGENT_CHECKLIST Index

This file indexes all `AGENT_CHECKLIST.md` files in the repository and summarizes what each one contains so agents can quickly locate the right checklist for a given component.

**Generated:** 2026-12-08 20:06 UTC

## Maintenance contract

- Treat this file as a **generated artifact**.
- Regenerate it whenever a `AGENT_CHECKLIST.md` is added, removed, renamed, or materially changed.
- Recommended repo implementation: run this generator in a pre-commit hook and in CI, and fail the build if the generated file differs from the checked-in copy.

**Indexed AGENT_CHECKLIST.md count:** 210

## Apps

### [apps/agent_api/AGENT_CHECKLIST.md](apps/agent_api/AGENT_CHECKLIST.md)
- **Title:** agent_api — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to the agent_api service — the orchestration surface for prompts, plans, HITL states, and AI-facing flows.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** component/service guide with responsibilities, local usage, and related docs

### [apps/core_api/AGENT_CHECKLIST.md](apps/core_api/AGENT_CHECKLIST.md)
- **Title:** core_api — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to core_api — the deterministic backend surface owning framework-level APIs, service migrations, UI metadata endpoints, and composition endpoints.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** component/service guide with responsibilities, local usage, and related docs

### [apps/edge_gateway/AGENT_CHECKLIST.md](apps/edge_gateway/AGENT_CHECKLIST.md)
- **Title:** edge_gateway — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails and mandatory checks for changes to the edge_gateway — the placeholder edge/robotics integration surface for on-prem deployments.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Observability requirements, …
- **Use this file for:** component/service guide with responsibilities, local usage, and related docs

### [apps/enterprise_core_gateway/AGENT_CHECKLIST.md](apps/enterprise_core_gateway/AGENT_CHECKLIST.md)
- **Title:** enterprise_core_gateway — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-23
- **Summary:** Guard rails and mandatory checks for changes to enterprise_core_gateway — the framework-side gateway to the external ORPRA.AI Enterprise Core RAG module. This component handles auth, tenancy, observability, and protocol translation for RAG requests.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Observability requirements, …
- **Use this file for:** component/service guide with responsibilities, local usage, and related docs

### [apps/job_worker/AGENT_CHECKLIST.md](apps/job_worker/AGENT_CHECKLIST.md)
- **Title:** job_worker — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails and mandatory checks for changes to the job_worker service — the background execution surface for scheduled jobs, long-running tasks, and maintenance work.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Observability requirements, …
- **Use this file for:** component/service guide with responsibilities, local usage, and related docs

### [apps/mcp_server/AGENT_CHECKLIST.md](apps/mcp_server/AGENT_CHECKLIST.md)
- **Title:** mcp_server — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-11-23
- **Summary:** Guard rails and mandatory checks for changes to mcp_server — the Model Context Protocol surface exposing deterministic tools to external AI clients and IDEs.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** component/service guide with responsibilities, local usage, and related docs

### [apps/mocks/enterprise_core_mock/AGENT_CHECKLIST.md](apps/mocks/enterprise_core_mock/AGENT_CHECKLIST.md)
- **Title:** enterprise_core_mock — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the Enterprise Core mock service — a contract simulator for dev/test, not production logic.
- **Key sections:** Purpose, Read before changing anything, Never do this, See also
- **Use this file for:** component/service guide with responsibilities, local usage, and related docs

### [apps/ui_shell/AGENT_CHECKLIST.md](apps/ui_shell/AGENT_CHECKLIST.md)
- **Title:** ui_shell — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to ui_shell — the SvelteKit app shell demonstrating metadata-driven list/card views, omnibar behaviour, and session bootstrap.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** component/service guide with responsibilities, local usage, and related docs

## Libs

### [libs/dibaso_address/AGENT_CHECKLIST.md](libs/dibaso_address/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_address
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-12-08
- **Summary:** Guard rails for address identity from official reference data (plan 192).
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_ai_runtime/AGENT_CHECKLIST.md](libs/dibaso_ai_runtime/AGENT_CHECKLIST.md)
- **Title:** dibaso_ai_runtime — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_ai_runtime — the shared AI-provider runtime layer with provider abstraction, retry/deadline/circuit primitives, and offline mock support.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_collaboration/AGENT_CHECKLIST.md](libs/dibaso_collaboration/AGENT_CHECKLIST.md)
- **Title:** AGENT_CHECKLIST — dibaso_collaboration
- **Audience:** AI coding agents
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to `dibaso_collaboration` — the shared collaboration library providing models, services, authorization, and visibility scopes for threads, comments, annotations, groups, and notifications.
- **Key sections:** Purpose, Before making changes, After making changes, Cross-cutting rules (apply to all Python components), Related docs
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_common/AGENT_CHECKLIST.md](libs/dibaso_common/AGENT_CHECKLIST.md)
- **Title:** dibaso_common — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to dibaso_common — the shared Python infrastructure library providing security context, error envelopes, and cross-cutting utilities.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_common/src/dibaso_common/observability/AGENT_CHECKLIST.md](libs/dibaso_common/src/dibaso_common/observability/AGENT_CHECKLIST.md)
- **Title:** dibaso_common.observability — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to the observability subpackage — the shared observability substrate (logging, metrics, tracing helpers) used by all backend services.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_composition/AGENT_CHECKLIST.md](libs/dibaso_composition/AGENT_CHECKLIST.md)
- **Title:** dibaso_composition — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_composition — the Core Composition Framework (CCF) handling extension discovery, conflict detection, ordering, and activation planning.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_enterprise_core_client/AGENT_CHECKLIST.md](libs/dibaso_enterprise_core_client/AGENT_CHECKLIST.md)
- **Title:** dibaso_enterprise_core_client — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for changes to the Enterprise Core typed client — the canonical way for dibaso-core applications to access the external Enterprise Core service.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Never do this, See also
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_enterprise_core_contracts/AGENT_CHECKLIST.md](libs/dibaso_enterprise_core_contracts/AGENT_CHECKLIST.md)
- **Title:** dibaso_enterprise_core_contracts — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for changes to the Enterprise Core contracts package — the public typed interface for the external ORPRA.AI Enterprise Core RAG service boundary.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Never do this, See also
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_examples/AGENT_CHECKLIST.md](libs/dibaso_examples/AGENT_CHECKLIST.md)
- **Title:** dibaso_examples — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_examples — the runtime home for public reference extensions and bundles demonstrating framework extensibility.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_query_catalog/AGENT_CHECKLIST.md](libs/dibaso_query_catalog/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_query_catalog
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the query catalog compiler, repository, runtime loader, and snapshot-aware cache.
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_query_contracts/AGENT_CHECKLIST.md](libs/dibaso_query_contracts/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_query_contracts
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the query contracts package — pure Pydantic models and enums, no runtime logic.
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_query_introspection/AGENT_CHECKLIST.md](libs/dibaso_query_introspection/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_query_introspection
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the query introspection library — SQLAlchemy and extension metadata scanning.
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_rust_bindings/AGENT_CHECKLIST.md](libs/dibaso_rust_bindings/AGENT_CHECKLIST.md)
- **Title:** dibaso_rust_bindings — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_rust_bindings — the Python-facing binding layer (PyO3) for Rust code used by the framework.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_testkit/AGENT_CHECKLIST.md](libs/dibaso_testkit/AGENT_CHECKLIST.md)
- **Title:** dibaso_testkit — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_testkit — testing helpers providing isolated, deterministic integration and system test fixtures.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_ui_runtime/AGENT_CHECKLIST.md](libs/dibaso_ui_runtime/AGENT_CHECKLIST.md)
- **Title:** dibaso_ui_runtime — AGENT CHECKLIST
- **Audience:** AI coding agents first, humans second.
- **Last reviewed:** 2026-05-18
- **Summary:** `libs/dibaso_ui_runtime` is the **only** home for the framework-level generic entity UI runtime. It owns: - `EntityRegistry` and registration interfaces (`SchemaProvider`,
- **Key sections:** Purpose, Before making changes, Cross-cutting rules, After making changes, Related docs
- **Use this file for:** shared library guide describing abstractions and intended consumers

### [libs/dibaso_workflows/AGENT_CHECKLIST.md](libs/dibaso_workflows/AGENT_CHECKLIST.md)
- **Title:** AGENT_CHECKLIST — dibaso_workflows
- **Audience:** AI coding agents
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to `dibaso_workflows` — the shared workflow library providing contracts, compiler, runtime, scheduler, executors, and collaboration notification integration.
- **Key sections:** Purpose, Before making changes, After making changes, Cross-cutting rules (apply to all Python components), Related docs
- **Use this file for:** shared library guide describing abstractions and intended consumers

## Packages

### [packages/dibaso-chat/AGENT_CHECKLIST.md](packages/dibaso-chat/AGENT_CHECKLIST.md)
- **Title:** dibaso-chat — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-chat — the omnibar, chat-shell, and related UI primitives for the chat-first UX.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** frontend package guide describing contracts, rendering, and integration boundaries

### [packages/dibaso-formatting/AGENT_CHECKLIST.md](packages/dibaso-formatting/AGENT_CHECKLIST.md)
- **Title:** dibaso-formatting — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-formatting — safe formatting and presentation-rule helpers for list/card rendering.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** frontend package guide describing contracts, rendering, and integration boundaries

### [packages/dibaso-grid/AGENT_CHECKLIST.md](packages/dibaso-grid/AGENT_CHECKLIST.md)
- **Title:** dibaso-grid — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-grid — the thin AG Grid Svelte wrapper for list-heavy business views.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** frontend package guide describing contracts, rendering, and integration boundaries

### [packages/dibaso-ui-contracts/AGENT_CHECKLIST.md](packages/dibaso-ui-contracts/AGENT_CHECKLIST.md)
- **Title:** dibaso-ui-contracts — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-ui-contracts — shared TypeScript/Zod contracts for entity schemas, list/card metadata, omnibar results, and personalization state.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** frontend package guide describing contracts, rendering, and integration boundaries

### [packages/dibaso-ui-renderer/AGENT_CHECKLIST.md](packages/dibaso-ui-renderer/AGENT_CHECKLIST.md)
- **Title:** dibaso-ui-renderer — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-ui-renderer — metadata-driven card/detail rendering primitives for the UI shell.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** frontend package guide describing contracts, rendering, and integration boundaries

## Crates

### [crates/dibaso_rust_core/AGENT_CHECKLIST.md](crates/dibaso_rust_core/AGENT_CHECKLIST.md)
- **Title:** dibaso_rust_core — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_rust_core — pure Rust implementations for performance-sensitive and low-level framework functionality.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** Rust workspace/crate guide for low-level performance or bindings components

## Other

### [.claude/worktrees/agent-a2fe4e06e95ef1503/apps/agent_api/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/apps/agent_api/AGENT_CHECKLIST.md)
- **Title:** agent_api — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to the agent_api service — the orchestration surface for prompts, plans, HITL states, and AI-facing flows.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/apps/core_api/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/apps/core_api/AGENT_CHECKLIST.md)
- **Title:** core_api — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to core_api — the deterministic backend surface owning framework-level APIs, service migrations, UI metadata endpoints, and composition endpoints.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/apps/edge_gateway/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/apps/edge_gateway/AGENT_CHECKLIST.md)
- **Title:** edge_gateway — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails and mandatory checks for changes to the edge_gateway — the placeholder edge/robotics integration surface for on-prem deployments.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Observability requirements, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/apps/enterprise_core_gateway/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/apps/enterprise_core_gateway/AGENT_CHECKLIST.md)
- **Title:** enterprise_core_gateway — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-23
- **Summary:** Guard rails and mandatory checks for changes to enterprise_core_gateway — the framework-side gateway to the external ORPRA.AI Enterprise Core RAG module. This component handles auth, tenancy, observability, and protocol translation for RAG requests.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Observability requirements, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/apps/job_worker/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/apps/job_worker/AGENT_CHECKLIST.md)
- **Title:** job_worker — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails and mandatory checks for changes to the job_worker service — the background execution surface for scheduled jobs, long-running tasks, and maintenance work.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Observability requirements, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/apps/mcp_server/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/apps/mcp_server/AGENT_CHECKLIST.md)
- **Title:** mcp_server — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-11-23
- **Summary:** Guard rails and mandatory checks for changes to mcp_server — the Model Context Protocol surface exposing deterministic tools to external AI clients and IDEs.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/apps/mocks/enterprise_core_mock/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/apps/mocks/enterprise_core_mock/AGENT_CHECKLIST.md)
- **Title:** enterprise_core_mock — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the Enterprise Core mock service — a contract simulator for dev/test, not production logic.
- **Key sections:** Purpose, Read before changing anything, Never do this, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/apps/ui_shell/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/apps/ui_shell/AGENT_CHECKLIST.md)
- **Title:** ui_shell — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to ui_shell — the SvelteKit app shell demonstrating metadata-driven list/card views, omnibar behaviour, and session bootstrap.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/crates/dibaso_rust_core/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/crates/dibaso_rust_core/AGENT_CHECKLIST.md)
- **Title:** dibaso_rust_core — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_rust_core — pure Rust implementations for performance-sensitive and low-level framework functionality.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_address/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_address/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_address
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-12-08
- **Summary:** Guard rails for address identity from official reference data (plan 192).
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_ai_runtime/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_ai_runtime/AGENT_CHECKLIST.md)
- **Title:** dibaso_ai_runtime — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_ai_runtime — the shared AI-provider runtime layer with provider abstraction, retry/deadline/circuit primitives, and offline mock support.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_collaboration/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_collaboration/AGENT_CHECKLIST.md)
- **Title:** AGENT_CHECKLIST — dibaso_collaboration
- **Audience:** AI coding agents
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to `dibaso_collaboration` — the shared collaboration library providing models, services, authorization, and visibility scopes for threads, comments, annotations, groups, and notifications.
- **Key sections:** Purpose, Before making changes, After making changes, Cross-cutting rules (apply to all Python components), Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_common/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_common/AGENT_CHECKLIST.md)
- **Title:** dibaso_common — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to dibaso_common — the shared Python infrastructure library providing security context, error envelopes, and cross-cutting utilities.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_common/src/dibaso_common/observability/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_common/src/dibaso_common/observability/AGENT_CHECKLIST.md)
- **Title:** dibaso_common.observability — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to the observability subpackage — the shared observability substrate (logging, metrics, tracing helpers) used by all backend services.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_composition/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_composition/AGENT_CHECKLIST.md)
- **Title:** dibaso_composition — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_composition — the Core Composition Framework (CCF) handling extension discovery, conflict detection, ordering, and activation planning.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_enterprise_core_client/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_enterprise_core_client/AGENT_CHECKLIST.md)
- **Title:** dibaso_enterprise_core_client — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for changes to the Enterprise Core typed client — the canonical way for dibaso-core applications to access the external Enterprise Core service.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Never do this, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_enterprise_core_contracts/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_enterprise_core_contracts/AGENT_CHECKLIST.md)
- **Title:** dibaso_enterprise_core_contracts — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for changes to the Enterprise Core contracts package — the public typed interface for the external ORPRA.AI Enterprise Core RAG service boundary.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Never do this, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_examples/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_examples/AGENT_CHECKLIST.md)
- **Title:** dibaso_examples — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_examples — the runtime home for public reference extensions and bundles demonstrating framework extensibility.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_query_catalog/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_query_catalog/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_query_catalog
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the query catalog compiler, repository, runtime loader, and snapshot-aware cache.
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_query_contracts/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_query_contracts/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_query_contracts
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the query contracts package — pure Pydantic models and enums, no runtime logic.
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_query_introspection/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_query_introspection/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_query_introspection
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the query introspection library — SQLAlchemy and extension metadata scanning.
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_rust_bindings/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_rust_bindings/AGENT_CHECKLIST.md)
- **Title:** dibaso_rust_bindings — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_rust_bindings — the Python-facing binding layer (PyO3) for Rust code used by the framework.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_testkit/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_testkit/AGENT_CHECKLIST.md)
- **Title:** dibaso_testkit — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_testkit — testing helpers providing isolated, deterministic integration and system test fixtures.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_ui_runtime/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_ui_runtime/AGENT_CHECKLIST.md)
- **Title:** dibaso_ui_runtime — AGENT CHECKLIST
- **Audience:** AI coding agents first, humans second.
- **Last reviewed:** 2026-05-18
- **Summary:** `libs/dibaso_ui_runtime` is the **only** home for the framework-level generic entity UI runtime. It owns: - `EntityRegistry` and registration interfaces (`SchemaProvider`,
- **Key sections:** Purpose, Before making changes, Cross-cutting rules, After making changes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_workflows/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/libs/dibaso_workflows/AGENT_CHECKLIST.md)
- **Title:** AGENT_CHECKLIST — dibaso_workflows
- **Audience:** AI coding agents
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to `dibaso_workflows` — the shared workflow library providing contracts, compiler, runtime, scheduler, executors, and collaboration notification integration.
- **Key sections:** Purpose, Before making changes, After making changes, Cross-cutting rules (apply to all Python components), Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/packages/dibaso-chat/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/packages/dibaso-chat/AGENT_CHECKLIST.md)
- **Title:** dibaso-chat — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-chat — the omnibar, chat-shell, and related UI primitives for the chat-first UX.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/packages/dibaso-formatting/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/packages/dibaso-formatting/AGENT_CHECKLIST.md)
- **Title:** dibaso-formatting — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-formatting — safe formatting and presentation-rule helpers for list/card rendering.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/packages/dibaso-grid/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/packages/dibaso-grid/AGENT_CHECKLIST.md)
- **Title:** dibaso-grid — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-grid — the thin AG Grid Svelte wrapper for list-heavy business views.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/packages/dibaso-ui-contracts/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/packages/dibaso-ui-contracts/AGENT_CHECKLIST.md)
- **Title:** dibaso-ui-contracts — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-ui-contracts — shared TypeScript/Zod contracts for entity schemas, list/card metadata, omnibar results, and personalization state.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a2fe4e06e95ef1503/packages/dibaso-ui-renderer/AGENT_CHECKLIST.md](.claude/worktrees/agent-a2fe4e06e95ef1503/packages/dibaso-ui-renderer/AGENT_CHECKLIST.md)
- **Title:** dibaso-ui-renderer — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-ui-renderer — metadata-driven card/detail rendering primitives for the UI shell.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/apps/agent_api/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/apps/agent_api/AGENT_CHECKLIST.md)
- **Title:** agent_api — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to the agent_api service — the orchestration surface for prompts, plans, HITL states, and AI-facing flows.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/apps/core_api/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/apps/core_api/AGENT_CHECKLIST.md)
- **Title:** core_api — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to core_api — the deterministic backend surface owning framework-level APIs, service migrations, UI metadata endpoints, and composition endpoints.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/apps/edge_gateway/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/apps/edge_gateway/AGENT_CHECKLIST.md)
- **Title:** edge_gateway — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails and mandatory checks for changes to the edge_gateway — the placeholder edge/robotics integration surface for on-prem deployments.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Observability requirements, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/apps/enterprise_core_gateway/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/apps/enterprise_core_gateway/AGENT_CHECKLIST.md)
- **Title:** enterprise_core_gateway — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-23
- **Summary:** Guard rails and mandatory checks for changes to enterprise_core_gateway — the framework-side gateway to the external ORPRA.AI Enterprise Core RAG module. This component handles auth, tenancy, observability, and protocol translation for RAG requests.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Observability requirements, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/apps/job_worker/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/apps/job_worker/AGENT_CHECKLIST.md)
- **Title:** job_worker — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails and mandatory checks for changes to the job_worker service — the background execution surface for scheduled jobs, long-running tasks, and maintenance work.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Observability requirements, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/apps/mcp_server/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/apps/mcp_server/AGENT_CHECKLIST.md)
- **Title:** mcp_server — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-11-23
- **Summary:** Guard rails and mandatory checks for changes to mcp_server — the Model Context Protocol surface exposing deterministic tools to external AI clients and IDEs.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/apps/mocks/enterprise_core_mock/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/apps/mocks/enterprise_core_mock/AGENT_CHECKLIST.md)
- **Title:** enterprise_core_mock — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the Enterprise Core mock service — a contract simulator for dev/test, not production logic.
- **Key sections:** Purpose, Read before changing anything, Never do this, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/apps/ui_shell/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/apps/ui_shell/AGENT_CHECKLIST.md)
- **Title:** ui_shell — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to ui_shell — the SvelteKit app shell demonstrating metadata-driven list/card views, omnibar behaviour, and session bootstrap.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/crates/dibaso_rust_core/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/crates/dibaso_rust_core/AGENT_CHECKLIST.md)
- **Title:** dibaso_rust_core — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_rust_core — pure Rust implementations for performance-sensitive and low-level framework functionality.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_address/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_address/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_address
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-12-08
- **Summary:** Guard rails for address identity from official reference data (plan 192).
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_ai_runtime/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_ai_runtime/AGENT_CHECKLIST.md)
- **Title:** dibaso_ai_runtime — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_ai_runtime — the shared AI-provider runtime layer with provider abstraction, retry/deadline/circuit primitives, and offline mock support.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_collaboration/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_collaboration/AGENT_CHECKLIST.md)
- **Title:** AGENT_CHECKLIST — dibaso_collaboration
- **Audience:** AI coding agents
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to `dibaso_collaboration` — the shared collaboration library providing models, services, authorization, and visibility scopes for threads, comments, annotations, groups, and notifications.
- **Key sections:** Purpose, Before making changes, After making changes, Cross-cutting rules (apply to all Python components), Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_common/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_common/AGENT_CHECKLIST.md)
- **Title:** dibaso_common — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to dibaso_common — the shared Python infrastructure library providing security context, error envelopes, and cross-cutting utilities.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_common/src/dibaso_common/observability/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_common/src/dibaso_common/observability/AGENT_CHECKLIST.md)
- **Title:** dibaso_common.observability — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to the observability subpackage — the shared observability substrate (logging, metrics, tracing helpers) used by all backend services.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_composition/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_composition/AGENT_CHECKLIST.md)
- **Title:** dibaso_composition — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_composition — the Core Composition Framework (CCF) handling extension discovery, conflict detection, ordering, and activation planning.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_enterprise_core_client/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_enterprise_core_client/AGENT_CHECKLIST.md)
- **Title:** dibaso_enterprise_core_client — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for changes to the Enterprise Core typed client — the canonical way for dibaso-core applications to access the external Enterprise Core service.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Never do this, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_enterprise_core_contracts/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_enterprise_core_contracts/AGENT_CHECKLIST.md)
- **Title:** dibaso_enterprise_core_contracts — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for changes to the Enterprise Core contracts package — the public typed interface for the external ORPRA.AI Enterprise Core RAG service boundary.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Never do this, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_examples/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_examples/AGENT_CHECKLIST.md)
- **Title:** dibaso_examples — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_examples — the runtime home for public reference extensions and bundles demonstrating framework extensibility.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_query_catalog/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_query_catalog/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_query_catalog
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the query catalog compiler, repository, runtime loader, and snapshot-aware cache.
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_query_contracts/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_query_contracts/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_query_contracts
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the query contracts package — pure Pydantic models and enums, no runtime logic.
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_query_introspection/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_query_introspection/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_query_introspection
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the query introspection library — SQLAlchemy and extension metadata scanning.
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_rust_bindings/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_rust_bindings/AGENT_CHECKLIST.md)
- **Title:** dibaso_rust_bindings — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_rust_bindings — the Python-facing binding layer (PyO3) for Rust code used by the framework.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_testkit/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_testkit/AGENT_CHECKLIST.md)
- **Title:** dibaso_testkit — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_testkit — testing helpers providing isolated, deterministic integration and system test fixtures.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_ui_runtime/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_ui_runtime/AGENT_CHECKLIST.md)
- **Title:** dibaso_ui_runtime — AGENT CHECKLIST
- **Audience:** AI coding agents first, humans second.
- **Last reviewed:** 2026-05-18
- **Summary:** `libs/dibaso_ui_runtime` is the **only** home for the framework-level generic entity UI runtime. It owns: - `EntityRegistry` and registration interfaces (`SchemaProvider`,
- **Key sections:** Purpose, Before making changes, Cross-cutting rules, After making changes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_workflows/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/libs/dibaso_workflows/AGENT_CHECKLIST.md)
- **Title:** AGENT_CHECKLIST — dibaso_workflows
- **Audience:** AI coding agents
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to `dibaso_workflows` — the shared workflow library providing contracts, compiler, runtime, scheduler, executors, and collaboration notification integration.
- **Key sections:** Purpose, Before making changes, After making changes, Cross-cutting rules (apply to all Python components), Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/packages/dibaso-chat/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/packages/dibaso-chat/AGENT_CHECKLIST.md)
- **Title:** dibaso-chat — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-chat — the omnibar, chat-shell, and related UI primitives for the chat-first UX.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/packages/dibaso-formatting/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/packages/dibaso-formatting/AGENT_CHECKLIST.md)
- **Title:** dibaso-formatting — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-formatting — safe formatting and presentation-rule helpers for list/card rendering.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/packages/dibaso-grid/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/packages/dibaso-grid/AGENT_CHECKLIST.md)
- **Title:** dibaso-grid — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-grid — the thin AG Grid Svelte wrapper for list-heavy business views.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/packages/dibaso-ui-contracts/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/packages/dibaso-ui-contracts/AGENT_CHECKLIST.md)
- **Title:** dibaso-ui-contracts — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-ui-contracts — shared TypeScript/Zod contracts for entity schemas, list/card metadata, omnibar results, and personalization state.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a78141bd1fd24bd48/packages/dibaso-ui-renderer/AGENT_CHECKLIST.md](.claude/worktrees/agent-a78141bd1fd24bd48/packages/dibaso-ui-renderer/AGENT_CHECKLIST.md)
- **Title:** dibaso-ui-renderer — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-ui-renderer — metadata-driven card/detail rendering primitives for the UI shell.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/agent_api/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/agent_api/AGENT_CHECKLIST.md)
- **Title:** agent_api — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to the agent_api service — the orchestration surface for prompts, plans, HITL states, and AI-facing flows.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/core_api/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/core_api/AGENT_CHECKLIST.md)
- **Title:** core_api — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to core_api — the deterministic backend surface owning framework-level APIs, service migrations, UI metadata endpoints, and composition endpoints.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/edge_gateway/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/edge_gateway/AGENT_CHECKLIST.md)
- **Title:** edge_gateway — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails and mandatory checks for changes to the edge_gateway — the placeholder edge/robotics integration surface for on-prem deployments.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Observability requirements, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/enterprise_core_gateway/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/enterprise_core_gateway/AGENT_CHECKLIST.md)
- **Title:** enterprise_core_gateway — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-23
- **Summary:** Guard rails and mandatory checks for changes to enterprise_core_gateway — the framework-side gateway to the external ORPRA.AI Enterprise Core RAG module. This component handles auth, tenancy, observability, and protocol translation for RAG requests.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Observability requirements, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/job_worker/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/job_worker/AGENT_CHECKLIST.md)
- **Title:** job_worker — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails and mandatory checks for changes to the job_worker service — the background execution surface for scheduled jobs, long-running tasks, and maintenance work.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Observability requirements, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/mcp_server/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/mcp_server/AGENT_CHECKLIST.md)
- **Title:** mcp_server — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-11-23
- **Summary:** Guard rails and mandatory checks for changes to mcp_server — the Model Context Protocol surface exposing deterministic tools to external AI clients and IDEs.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/mocks/enterprise_core_mock/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/mocks/enterprise_core_mock/AGENT_CHECKLIST.md)
- **Title:** enterprise_core_mock — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the Enterprise Core mock service — a contract simulator for dev/test, not production logic.
- **Key sections:** Purpose, Read before changing anything, Never do this, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/ui_shell/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/apps/ui_shell/AGENT_CHECKLIST.md)
- **Title:** ui_shell — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to ui_shell — the SvelteKit app shell demonstrating metadata-driven list/card views, omnibar behaviour, and session bootstrap.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/crates/dibaso_rust_core/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/crates/dibaso_rust_core/AGENT_CHECKLIST.md)
- **Title:** dibaso_rust_core — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_rust_core — pure Rust implementations for performance-sensitive and low-level framework functionality.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_address/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_address/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_address
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-12-08
- **Summary:** Guard rails for address identity from official reference data (plan 192).
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_ai_runtime/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_ai_runtime/AGENT_CHECKLIST.md)
- **Title:** dibaso_ai_runtime — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_ai_runtime — the shared AI-provider runtime layer with provider abstraction, retry/deadline/circuit primitives, and offline mock support.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_collaboration/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_collaboration/AGENT_CHECKLIST.md)
- **Title:** AGENT_CHECKLIST — dibaso_collaboration
- **Audience:** AI coding agents
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to `dibaso_collaboration` — the shared collaboration library providing models, services, authorization, and visibility scopes for threads, comments, annotations, groups, and notifications.
- **Key sections:** Purpose, Before making changes, After making changes, Cross-cutting rules (apply to all Python components), Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_common/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_common/AGENT_CHECKLIST.md)
- **Title:** dibaso_common — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to dibaso_common — the shared Python infrastructure library providing security context, error envelopes, and cross-cutting utilities.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_common/src/dibaso_common/observability/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_common/src/dibaso_common/observability/AGENT_CHECKLIST.md)
- **Title:** dibaso_common.observability — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to the observability subpackage — the shared observability substrate (logging, metrics, tracing helpers) used by all backend services.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_composition/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_composition/AGENT_CHECKLIST.md)
- **Title:** dibaso_composition — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_composition — the Core Composition Framework (CCF) handling extension discovery, conflict detection, ordering, and activation planning.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_enterprise_core_client/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_enterprise_core_client/AGENT_CHECKLIST.md)
- **Title:** dibaso_enterprise_core_client — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for changes to the Enterprise Core typed client — the canonical way for dibaso-core applications to access the external Enterprise Core service.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Never do this, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_enterprise_core_contracts/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_enterprise_core_contracts/AGENT_CHECKLIST.md)
- **Title:** dibaso_enterprise_core_contracts — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for changes to the Enterprise Core contracts package — the public typed interface for the external ORPRA.AI Enterprise Core RAG service boundary.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Never do this, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_examples/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_examples/AGENT_CHECKLIST.md)
- **Title:** dibaso_examples — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_examples — the runtime home for public reference extensions and bundles demonstrating framework extensibility.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_query_catalog/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_query_catalog/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_query_catalog
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the query catalog compiler, repository, runtime loader, and snapshot-aware cache.
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_query_contracts/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_query_contracts/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_query_contracts
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the query contracts package — pure Pydantic models and enums, no runtime logic.
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_query_introspection/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_query_introspection/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_query_introspection
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the query introspection library — SQLAlchemy and extension metadata scanning.
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_rust_bindings/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_rust_bindings/AGENT_CHECKLIST.md)
- **Title:** dibaso_rust_bindings — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_rust_bindings — the Python-facing binding layer (PyO3) for Rust code used by the framework.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_testkit/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_testkit/AGENT_CHECKLIST.md)
- **Title:** dibaso_testkit — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_testkit — testing helpers providing isolated, deterministic integration and system test fixtures.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_ui_runtime/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_ui_runtime/AGENT_CHECKLIST.md)
- **Title:** dibaso_ui_runtime — AGENT CHECKLIST
- **Audience:** AI coding agents first, humans second.
- **Last reviewed:** 2026-05-18
- **Summary:** `libs/dibaso_ui_runtime` is the **only** home for the framework-level generic entity UI runtime. It owns: - `EntityRegistry` and registration interfaces (`SchemaProvider`,
- **Key sections:** Purpose, Before making changes, Cross-cutting rules, After making changes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_workflows/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/libs/dibaso_workflows/AGENT_CHECKLIST.md)
- **Title:** AGENT_CHECKLIST — dibaso_workflows
- **Audience:** AI coding agents
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to `dibaso_workflows` — the shared workflow library providing contracts, compiler, runtime, scheduler, executors, and collaboration notification integration.
- **Key sections:** Purpose, Before making changes, After making changes, Cross-cutting rules (apply to all Python components), Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/packages/dibaso-chat/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/packages/dibaso-chat/AGENT_CHECKLIST.md)
- **Title:** dibaso-chat — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-chat — the omnibar, chat-shell, and related UI primitives for the chat-first UX.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/packages/dibaso-formatting/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/packages/dibaso-formatting/AGENT_CHECKLIST.md)
- **Title:** dibaso-formatting — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-formatting — safe formatting and presentation-rule helpers for list/card rendering.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/packages/dibaso-grid/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/packages/dibaso-grid/AGENT_CHECKLIST.md)
- **Title:** dibaso-grid — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-grid — the thin AG Grid Svelte wrapper for list-heavy business views.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/packages/dibaso-ui-contracts/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/packages/dibaso-ui-contracts/AGENT_CHECKLIST.md)
- **Title:** dibaso-ui-contracts — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-ui-contracts — shared TypeScript/Zod contracts for entity schemas, list/card metadata, omnibar results, and personalization state.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a7e70c7f7f22d5c25/packages/dibaso-ui-renderer/AGENT_CHECKLIST.md](.claude/worktrees/agent-a7e70c7f7f22d5c25/packages/dibaso-ui-renderer/AGENT_CHECKLIST.md)
- **Title:** dibaso-ui-renderer — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-ui-renderer — metadata-driven card/detail rendering primitives for the UI shell.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/apps/agent_api/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/apps/agent_api/AGENT_CHECKLIST.md)
- **Title:** agent_api — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to the agent_api service — the orchestration surface for prompts, plans, HITL states, and AI-facing flows.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/apps/core_api/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/apps/core_api/AGENT_CHECKLIST.md)
- **Title:** core_api — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to core_api — the deterministic backend surface owning framework-level APIs, service migrations, UI metadata endpoints, and composition endpoints.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/apps/edge_gateway/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/apps/edge_gateway/AGENT_CHECKLIST.md)
- **Title:** edge_gateway — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails and mandatory checks for changes to the edge_gateway — the placeholder edge/robotics integration surface for on-prem deployments.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Observability requirements, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/apps/enterprise_core_gateway/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/apps/enterprise_core_gateway/AGENT_CHECKLIST.md)
- **Title:** enterprise_core_gateway — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-23
- **Summary:** Guard rails and mandatory checks for changes to enterprise_core_gateway — the framework-side gateway to the external ORPRA.AI Enterprise Core RAG module. This component handles auth, tenancy, observability, and protocol translation for RAG requests.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Observability requirements, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/apps/job_worker/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/apps/job_worker/AGENT_CHECKLIST.md)
- **Title:** job_worker — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails and mandatory checks for changes to the job_worker service — the background execution surface for scheduled jobs, long-running tasks, and maintenance work.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Observability requirements, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/apps/mcp_server/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/apps/mcp_server/AGENT_CHECKLIST.md)
- **Title:** mcp_server — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-11-23
- **Summary:** Guard rails and mandatory checks for changes to mcp_server — the Model Context Protocol surface exposing deterministic tools to external AI clients and IDEs.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/apps/mocks/enterprise_core_mock/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/apps/mocks/enterprise_core_mock/AGENT_CHECKLIST.md)
- **Title:** enterprise_core_mock — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the Enterprise Core mock service — a contract simulator for dev/test, not production logic.
- **Key sections:** Purpose, Read before changing anything, Never do this, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/apps/ui_shell/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/apps/ui_shell/AGENT_CHECKLIST.md)
- **Title:** ui_shell — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to ui_shell — the SvelteKit app shell demonstrating metadata-driven list/card views, omnibar behaviour, and session bootstrap.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/crates/dibaso_rust_core/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/crates/dibaso_rust_core/AGENT_CHECKLIST.md)
- **Title:** dibaso_rust_core — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_rust_core — pure Rust implementations for performance-sensitive and low-level framework functionality.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_address/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_address/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_address
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-12-08
- **Summary:** Guard rails for address identity from official reference data (plan 192).
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_ai_runtime/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_ai_runtime/AGENT_CHECKLIST.md)
- **Title:** dibaso_ai_runtime — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_ai_runtime — the shared AI-provider runtime layer with provider abstraction, retry/deadline/circuit primitives, and offline mock support.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_collaboration/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_collaboration/AGENT_CHECKLIST.md)
- **Title:** AGENT_CHECKLIST — dibaso_collaboration
- **Audience:** AI coding agents
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to `dibaso_collaboration` — the shared collaboration library providing models, services, authorization, and visibility scopes for threads, comments, annotations, groups, and notifications.
- **Key sections:** Purpose, Before making changes, After making changes, Cross-cutting rules (apply to all Python components), Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_common/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_common/AGENT_CHECKLIST.md)
- **Title:** dibaso_common — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to dibaso_common — the shared Python infrastructure library providing security context, error envelopes, and cross-cutting utilities.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_common/src/dibaso_common/observability/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_common/src/dibaso_common/observability/AGENT_CHECKLIST.md)
- **Title:** dibaso_common.observability — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to the observability subpackage — the shared observability substrate (logging, metrics, tracing helpers) used by all backend services.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_composition/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_composition/AGENT_CHECKLIST.md)
- **Title:** dibaso_composition — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_composition — the Core Composition Framework (CCF) handling extension discovery, conflict detection, ordering, and activation planning.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_enterprise_core_client/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_enterprise_core_client/AGENT_CHECKLIST.md)
- **Title:** dibaso_enterprise_core_client — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for changes to the Enterprise Core typed client — the canonical way for dibaso-core applications to access the external Enterprise Core service.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Never do this, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_enterprise_core_contracts/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_enterprise_core_contracts/AGENT_CHECKLIST.md)
- **Title:** dibaso_enterprise_core_contracts — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for changes to the Enterprise Core contracts package — the public typed interface for the external ORPRA.AI Enterprise Core RAG service boundary.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Never do this, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_examples/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_examples/AGENT_CHECKLIST.md)
- **Title:** dibaso_examples — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_examples — the runtime home for public reference extensions and bundles demonstrating framework extensibility.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_query_catalog/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_query_catalog/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_query_catalog
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the query catalog compiler, repository, runtime loader, and snapshot-aware cache.
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_query_contracts/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_query_contracts/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_query_contracts
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the query contracts package — pure Pydantic models and enums, no runtime logic.
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_query_introspection/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_query_introspection/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_query_introspection
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the query introspection library — SQLAlchemy and extension metadata scanning.
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_rust_bindings/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_rust_bindings/AGENT_CHECKLIST.md)
- **Title:** dibaso_rust_bindings — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_rust_bindings — the Python-facing binding layer (PyO3) for Rust code used by the framework.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_testkit/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_testkit/AGENT_CHECKLIST.md)
- **Title:** dibaso_testkit — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_testkit — testing helpers providing isolated, deterministic integration and system test fixtures.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_ui_runtime/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_ui_runtime/AGENT_CHECKLIST.md)
- **Title:** dibaso_ui_runtime — AGENT CHECKLIST
- **Audience:** AI coding agents first, humans second.
- **Last reviewed:** 2026-05-18
- **Summary:** `libs/dibaso_ui_runtime` is the **only** home for the framework-level generic entity UI runtime. It owns: - `EntityRegistry` and registration interfaces (`SchemaProvider`,
- **Key sections:** Purpose, Before making changes, Cross-cutting rules, After making changes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_workflows/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/libs/dibaso_workflows/AGENT_CHECKLIST.md)
- **Title:** AGENT_CHECKLIST — dibaso_workflows
- **Audience:** AI coding agents
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to `dibaso_workflows` — the shared workflow library providing contracts, compiler, runtime, scheduler, executors, and collaboration notification integration.
- **Key sections:** Purpose, Before making changes, After making changes, Cross-cutting rules (apply to all Python components), Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/packages/dibaso-chat/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/packages/dibaso-chat/AGENT_CHECKLIST.md)
- **Title:** dibaso-chat — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-chat — the omnibar, chat-shell, and related UI primitives for the chat-first UX.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/packages/dibaso-formatting/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/packages/dibaso-formatting/AGENT_CHECKLIST.md)
- **Title:** dibaso-formatting — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-formatting — safe formatting and presentation-rule helpers for list/card rendering.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/packages/dibaso-grid/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/packages/dibaso-grid/AGENT_CHECKLIST.md)
- **Title:** dibaso-grid — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-grid — the thin AG Grid Svelte wrapper for list-heavy business views.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/packages/dibaso-ui-contracts/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/packages/dibaso-ui-contracts/AGENT_CHECKLIST.md)
- **Title:** dibaso-ui-contracts — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-ui-contracts — shared TypeScript/Zod contracts for entity schemas, list/card metadata, omnibar results, and personalization state.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-a8bb81e84adc3df83/packages/dibaso-ui-renderer/AGENT_CHECKLIST.md](.claude/worktrees/agent-a8bb81e84adc3df83/packages/dibaso-ui-renderer/AGENT_CHECKLIST.md)
- **Title:** dibaso-ui-renderer — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-ui-renderer — metadata-driven card/detail rendering primitives for the UI shell.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/apps/agent_api/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/apps/agent_api/AGENT_CHECKLIST.md)
- **Title:** agent_api — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to the agent_api service — the orchestration surface for prompts, plans, HITL states, and AI-facing flows.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/apps/core_api/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/apps/core_api/AGENT_CHECKLIST.md)
- **Title:** core_api — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to core_api — the deterministic backend surface owning framework-level APIs, service migrations, UI metadata endpoints, and composition endpoints.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/apps/edge_gateway/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/apps/edge_gateway/AGENT_CHECKLIST.md)
- **Title:** edge_gateway — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails and mandatory checks for changes to the edge_gateway — the placeholder edge/robotics integration surface for on-prem deployments.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Observability requirements, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/apps/enterprise_core_gateway/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/apps/enterprise_core_gateway/AGENT_CHECKLIST.md)
- **Title:** enterprise_core_gateway — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-23
- **Summary:** Guard rails and mandatory checks for changes to enterprise_core_gateway — the framework-side gateway to the external ORPRA.AI Enterprise Core RAG module. This component handles auth, tenancy, observability, and protocol translation for RAG requests.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Observability requirements, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/apps/job_worker/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/apps/job_worker/AGENT_CHECKLIST.md)
- **Title:** job_worker — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails and mandatory checks for changes to the job_worker service — the background execution surface for scheduled jobs, long-running tasks, and maintenance work.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Observability requirements, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/apps/mcp_server/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/apps/mcp_server/AGENT_CHECKLIST.md)
- **Title:** mcp_server — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-11-23
- **Summary:** Guard rails and mandatory checks for changes to mcp_server — the Model Context Protocol surface exposing deterministic tools to external AI clients and IDEs.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/apps/mocks/enterprise_core_mock/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/apps/mocks/enterprise_core_mock/AGENT_CHECKLIST.md)
- **Title:** enterprise_core_mock — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the Enterprise Core mock service — a contract simulator for dev/test, not production logic.
- **Key sections:** Purpose, Read before changing anything, Never do this, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/apps/ui_shell/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/apps/ui_shell/AGENT_CHECKLIST.md)
- **Title:** ui_shell — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to ui_shell — the SvelteKit app shell demonstrating metadata-driven list/card views, omnibar behaviour, and session bootstrap.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/crates/dibaso_rust_core/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/crates/dibaso_rust_core/AGENT_CHECKLIST.md)
- **Title:** dibaso_rust_core — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_rust_core — pure Rust implementations for performance-sensitive and low-level framework functionality.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_address/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_address/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_address
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-12-08
- **Summary:** Guard rails for address identity from official reference data (plan 192).
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_ai_runtime/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_ai_runtime/AGENT_CHECKLIST.md)
- **Title:** dibaso_ai_runtime — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_ai_runtime — the shared AI-provider runtime layer with provider abstraction, retry/deadline/circuit primitives, and offline mock support.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_collaboration/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_collaboration/AGENT_CHECKLIST.md)
- **Title:** AGENT_CHECKLIST — dibaso_collaboration
- **Audience:** AI coding agents
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to `dibaso_collaboration` — the shared collaboration library providing models, services, authorization, and visibility scopes for threads, comments, annotations, groups, and notifications.
- **Key sections:** Purpose, Before making changes, After making changes, Cross-cutting rules (apply to all Python components), Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_common/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_common/AGENT_CHECKLIST.md)
- **Title:** dibaso_common — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to dibaso_common — the shared Python infrastructure library providing security context, error envelopes, and cross-cutting utilities.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_common/src/dibaso_common/observability/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_common/src/dibaso_common/observability/AGENT_CHECKLIST.md)
- **Title:** dibaso_common.observability — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to the observability subpackage — the shared observability substrate (logging, metrics, tracing helpers) used by all backend services.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_composition/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_composition/AGENT_CHECKLIST.md)
- **Title:** dibaso_composition — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_composition — the Core Composition Framework (CCF) handling extension discovery, conflict detection, ordering, and activation planning.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_enterprise_core_client/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_enterprise_core_client/AGENT_CHECKLIST.md)
- **Title:** dibaso_enterprise_core_client — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for changes to the Enterprise Core typed client — the canonical way for dibaso-core applications to access the external Enterprise Core service.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Never do this, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_enterprise_core_contracts/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_enterprise_core_contracts/AGENT_CHECKLIST.md)
- **Title:** dibaso_enterprise_core_contracts — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for changes to the Enterprise Core contracts package — the public typed interface for the external ORPRA.AI Enterprise Core RAG service boundary.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Never do this, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_examples/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_examples/AGENT_CHECKLIST.md)
- **Title:** dibaso_examples — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_examples — the runtime home for public reference extensions and bundles demonstrating framework extensibility.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_query_catalog/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_query_catalog/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_query_catalog
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the query catalog compiler, repository, runtime loader, and snapshot-aware cache.
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_query_contracts/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_query_contracts/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_query_contracts
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the query contracts package — pure Pydantic models and enums, no runtime logic.
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_query_introspection/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_query_introspection/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_query_introspection
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the query introspection library — SQLAlchemy and extension metadata scanning.
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_rust_bindings/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_rust_bindings/AGENT_CHECKLIST.md)
- **Title:** dibaso_rust_bindings — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_rust_bindings — the Python-facing binding layer (PyO3) for Rust code used by the framework.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_testkit/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_testkit/AGENT_CHECKLIST.md)
- **Title:** dibaso_testkit — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_testkit — testing helpers providing isolated, deterministic integration and system test fixtures.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_ui_runtime/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_ui_runtime/AGENT_CHECKLIST.md)
- **Title:** dibaso_ui_runtime — AGENT CHECKLIST
- **Audience:** AI coding agents first, humans second.
- **Last reviewed:** 2026-05-18
- **Summary:** `libs/dibaso_ui_runtime` is the **only** home for the framework-level generic entity UI runtime. It owns: - `EntityRegistry` and registration interfaces (`SchemaProvider`,
- **Key sections:** Purpose, Before making changes, Cross-cutting rules, After making changes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_workflows/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/libs/dibaso_workflows/AGENT_CHECKLIST.md)
- **Title:** AGENT_CHECKLIST — dibaso_workflows
- **Audience:** AI coding agents
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to `dibaso_workflows` — the shared workflow library providing contracts, compiler, runtime, scheduler, executors, and collaboration notification integration.
- **Key sections:** Purpose, Before making changes, After making changes, Cross-cutting rules (apply to all Python components), Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/packages/dibaso-chat/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/packages/dibaso-chat/AGENT_CHECKLIST.md)
- **Title:** dibaso-chat — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-chat — the omnibar, chat-shell, and related UI primitives for the chat-first UX.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/packages/dibaso-formatting/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/packages/dibaso-formatting/AGENT_CHECKLIST.md)
- **Title:** dibaso-formatting — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-formatting — safe formatting and presentation-rule helpers for list/card rendering.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/packages/dibaso-grid/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/packages/dibaso-grid/AGENT_CHECKLIST.md)
- **Title:** dibaso-grid — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-grid — the thin AG Grid Svelte wrapper for list-heavy business views.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/packages/dibaso-ui-contracts/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/packages/dibaso-ui-contracts/AGENT_CHECKLIST.md)
- **Title:** dibaso-ui-contracts — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-ui-contracts — shared TypeScript/Zod contracts for entity schemas, list/card metadata, omnibar results, and personalization state.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ad4184c8cb980e966/packages/dibaso-ui-renderer/AGENT_CHECKLIST.md](.claude/worktrees/agent-ad4184c8cb980e966/packages/dibaso-ui-renderer/AGENT_CHECKLIST.md)
- **Title:** dibaso-ui-renderer — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-ui-renderer — metadata-driven card/detail rendering primitives for the UI shell.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/apps/agent_api/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/apps/agent_api/AGENT_CHECKLIST.md)
- **Title:** agent_api — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to the agent_api service — the orchestration surface for prompts, plans, HITL states, and AI-facing flows.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/apps/core_api/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/apps/core_api/AGENT_CHECKLIST.md)
- **Title:** core_api — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to core_api — the deterministic backend surface owning framework-level APIs, service migrations, UI metadata endpoints, and composition endpoints.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/apps/edge_gateway/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/apps/edge_gateway/AGENT_CHECKLIST.md)
- **Title:** edge_gateway — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails and mandatory checks for changes to the edge_gateway — the placeholder edge/robotics integration surface for on-prem deployments.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Observability requirements, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/apps/enterprise_core_gateway/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/apps/enterprise_core_gateway/AGENT_CHECKLIST.md)
- **Title:** enterprise_core_gateway — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-23
- **Summary:** Guard rails and mandatory checks for changes to enterprise_core_gateway — the framework-side gateway to the external ORPRA.AI Enterprise Core RAG module. This component handles auth, tenancy, observability, and protocol translation for RAG requests.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Observability requirements, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/apps/job_worker/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/apps/job_worker/AGENT_CHECKLIST.md)
- **Title:** job_worker — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails and mandatory checks for changes to the job_worker service — the background execution surface for scheduled jobs, long-running tasks, and maintenance work.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Observability requirements, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/apps/mcp_server/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/apps/mcp_server/AGENT_CHECKLIST.md)
- **Title:** mcp_server — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-11-23
- **Summary:** Guard rails and mandatory checks for changes to mcp_server — the Model Context Protocol surface exposing deterministic tools to external AI clients and IDEs.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/apps/mocks/enterprise_core_mock/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/apps/mocks/enterprise_core_mock/AGENT_CHECKLIST.md)
- **Title:** enterprise_core_mock — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the Enterprise Core mock service — a contract simulator for dev/test, not production logic.
- **Key sections:** Purpose, Read before changing anything, Never do this, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/apps/ui_shell/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/apps/ui_shell/AGENT_CHECKLIST.md)
- **Title:** ui_shell — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to ui_shell — the SvelteKit app shell demonstrating metadata-driven list/card views, omnibar behaviour, and session bootstrap.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/crates/dibaso_rust_core/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/crates/dibaso_rust_core/AGENT_CHECKLIST.md)
- **Title:** dibaso_rust_core — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_rust_core — pure Rust implementations for performance-sensitive and low-level framework functionality.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_address/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_address/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_address
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-12-08
- **Summary:** Guard rails for address identity from official reference data (plan 192).
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_ai_runtime/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_ai_runtime/AGENT_CHECKLIST.md)
- **Title:** dibaso_ai_runtime — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_ai_runtime — the shared AI-provider runtime layer with provider abstraction, retry/deadline/circuit primitives, and offline mock support.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_collaboration/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_collaboration/AGENT_CHECKLIST.md)
- **Title:** AGENT_CHECKLIST — dibaso_collaboration
- **Audience:** AI coding agents
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to `dibaso_collaboration` — the shared collaboration library providing models, services, authorization, and visibility scopes for threads, comments, annotations, groups, and notifications.
- **Key sections:** Purpose, Before making changes, After making changes, Cross-cutting rules (apply to all Python components), Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_common/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_common/AGENT_CHECKLIST.md)
- **Title:** dibaso_common — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to dibaso_common — the shared Python infrastructure library providing security context, error envelopes, and cross-cutting utilities.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_common/src/dibaso_common/observability/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_common/src/dibaso_common/observability/AGENT_CHECKLIST.md)
- **Title:** dibaso_common.observability — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to the observability subpackage — the shared observability substrate (logging, metrics, tracing helpers) used by all backend services.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_composition/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_composition/AGENT_CHECKLIST.md)
- **Title:** dibaso_composition — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_composition — the Core Composition Framework (CCF) handling extension discovery, conflict detection, ordering, and activation planning.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_enterprise_core_client/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_enterprise_core_client/AGENT_CHECKLIST.md)
- **Title:** dibaso_enterprise_core_client — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for changes to the Enterprise Core typed client — the canonical way for dibaso-core applications to access the external Enterprise Core service.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Never do this, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_enterprise_core_contracts/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_enterprise_core_contracts/AGENT_CHECKLIST.md)
- **Title:** dibaso_enterprise_core_contracts — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for changes to the Enterprise Core contracts package — the public typed interface for the external ORPRA.AI Enterprise Core RAG service boundary.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Never do this, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_examples/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_examples/AGENT_CHECKLIST.md)
- **Title:** dibaso_examples — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_examples — the runtime home for public reference extensions and bundles demonstrating framework extensibility.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_query_catalog/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_query_catalog/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_query_catalog
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the query catalog compiler, repository, runtime loader, and snapshot-aware cache.
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_query_contracts/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_query_contracts/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_query_contracts
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the query contracts package — pure Pydantic models and enums, no runtime logic.
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_query_introspection/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_query_introspection/AGENT_CHECKLIST.md)
- **Title:** Agent Checklist — dibaso_query_introspection
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-25
- **Summary:** Guard rails for the query introspection library — SQLAlchemy and extension metadata scanning.
- **Key sections:** Purpose, Stop conditions, Guardrails, See also
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_rust_bindings/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_rust_bindings/AGENT_CHECKLIST.md)
- **Title:** dibaso_rust_bindings — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_rust_bindings — the Python-facing binding layer (PyO3) for Rust code used by the framework.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_testkit/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_testkit/AGENT_CHECKLIST.md)
- **Title:** dibaso_testkit — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso_testkit — testing helpers providing isolated, deterministic integration and system test fixtures.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Stop conditions, Required docs/artifacts to update, …
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_ui_runtime/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_ui_runtime/AGENT_CHECKLIST.md)
- **Title:** dibaso_ui_runtime — AGENT CHECKLIST
- **Audience:** AI coding agents first, humans second.
- **Last reviewed:** 2026-05-18
- **Summary:** `libs/dibaso_ui_runtime` is the **only** home for the framework-level generic entity UI runtime. It owns: - `EntityRegistry` and registration interfaces (`SchemaProvider`,
- **Key sections:** Purpose, Before making changes, Cross-cutting rules, After making changes, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_workflows/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/libs/dibaso_workflows/AGENT_CHECKLIST.md)
- **Title:** AGENT_CHECKLIST — dibaso_workflows
- **Audience:** AI coding agents
- **Last reviewed:** 2026-04-15
- **Summary:** Guard rails and mandatory checks for changes to `dibaso_workflows` — the shared workflow library providing contracts, compiler, runtime, scheduler, executors, and collaboration notification integration.
- **Key sections:** Purpose, Before making changes, After making changes, Cross-cutting rules (apply to all Python components), Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/packages/dibaso-chat/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/packages/dibaso-chat/AGENT_CHECKLIST.md)
- **Title:** dibaso-chat — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-chat — the omnibar, chat-shell, and related UI primitives for the chat-first UX.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/packages/dibaso-formatting/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/packages/dibaso-formatting/AGENT_CHECKLIST.md)
- **Title:** dibaso-formatting — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-formatting — safe formatting and presentation-rule helpers for list/card rendering.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/packages/dibaso-grid/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/packages/dibaso-grid/AGENT_CHECKLIST.md)
- **Title:** dibaso-grid — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-grid — the thin AG Grid Svelte wrapper for list-heavy business views.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/packages/dibaso-ui-contracts/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/packages/dibaso-ui-contracts/AGENT_CHECKLIST.md)
- **Title:** dibaso-ui-contracts — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-ui-contracts — shared TypeScript/Zod contracts for entity schemas, list/card metadata, omnibar results, and personalization state.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

### [.claude/worktrees/agent-ae6ad557068ead3c3/packages/dibaso-ui-renderer/AGENT_CHECKLIST.md](.claude/worktrees/agent-ae6ad557068ead3c3/packages/dibaso-ui-renderer/AGENT_CHECKLIST.md)
- **Title:** dibaso-ui-renderer — AGENT CHECKLIST
- **Audience:** AI agents first, humans second
- **Last reviewed:** 2026-03-19
- **Summary:** Guard rails and mandatory checks for changes to dibaso-ui-renderer — metadata-driven card/detail rendering primitives for the UI shell.
- **Key sections:** Purpose, Read before changing anything, Required outputs for non-trivial changes, Validation steps, Never do this, Related docs
- **Use this file for:** documentation for this repository area

## Metadata compliance

All 210 files have the required metadata fields. ✅
## Suggested automation

1. Add this script as `scripts/generate_readme_index.py`.
2. Check the generated output into the repository root as `README_INDEX.md`.
3. Run it from a `pre-commit` hook so changes are caught before review.
4. Run it again in CI and fail if `git diff --exit-code` shows the index is stale.
5. If you later publish docs with MkDocs, add the generated index to your navigation so it is discoverable from the docs homepage.
