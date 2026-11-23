# mcp_server

**Audience:** humans and AI agents  
**Last reviewed:** 2026-05-28

## Purpose
`mcp_server` exposes a Model Context Protocol (MCP) surface on top of dibaso backend capabilities so external AI tools and IDEs can talk to the framework through a standard interface.

## Responsibilities
- host MCP transport and tool registration
- enforce auth context for tool execution
- bridge deterministic framework endpoints into MCP tools
- stay thin: no business truth should live here

## What this component does not own
- proprietary ERP business rules that belong in the private repository
- direct bypass of framework security, tenancy, or composition rules
- ad-hoc state that should instead be persisted through framework-owned tables or services

## Local usage
Run locally:
```bash
uvicorn mcp_server.main:app --host 0.0.0.0 --port 8030
```

Build image:
```bash
docker build -f apps/mcp_server/Dockerfile -t dibaso/mcp-server:local .
```

## Key endpoints
- `/health`
- `/metrics`
- `MCP streamable HTTP root`

## Registered tools

| Tool | Domain | Description |
|------|--------|-------------|
| `customer_search` | Master Data | Search contacts by name/city |
| `customer_preview_create` | Master Data | Dry-run create to detect duplicates |
| `customer_commit_create` | Master Data | Create or merge a customer contact |
| `customer_resolve_duplicate` | Master Data | Resolve a pending HITL review |
| `start_workflow` | Workflows | Start a run of the latest enabled definition for a slug |
| `get_workflow_status` | Workflows | Run status, tasks, and the 20 most recent events |
| `list_pending_approvals` | Workflows | Tasks in `WAITING_APPROVAL` (up to 50) |
| `approve_task` | Workflows | Approve a task waiting for approval |
| `rewind_run` | Workflows | Re-queue a run from a given node (bumps `run_revision`) |
| `add_workflow_comment` | Workflows | Comment on a run's collaboration thread |
| `check_inventory_levels` | Inventory | Check item levels across warehouses |
| `generate_unpaid_invoice_report` | Invoicing | Report unpaid invoices |

See [docs/mcp/tool_catalog.md](../../docs/mcp/tool_catalog.md) for full input/output schemas.

A machine-readable catalog is available at [public_catalog.json](public_catalog.json).

## Depends on
- `libs/dibaso_common`
- `apps/core_api`
- MCP-compatible clients

## Related docs
- [docs/mcp/README.md](../../docs/mcp/README.md)
- [docs/mcp/tool_catalog.md](../../docs/mcp/tool_catalog.md)
- [apps/mcp_server/AGENT_CHECKLIST.md](AGENT_CHECKLIST.md)
- [docs/examples/customer_master_data_stewardship.md](../../docs/examples/customer_master_data_stewardship.md)

## Contributor notes
- Read the local `AGENT_CHECKLIST.md` before making non-trivial changes.
- Keep examples, tests, and docs aligned with behavior.
- Prefer extending shared libraries over duplicating cross-cutting logic here.

## Runtime contract

Every dibaso backend service implements this minimum contract:

| Capability | Requirement |
|-----------|-------------|
| **Health** | `GET /health` returns `{"status": "ok", "service": "<name>"}` |
| **Metrics** | `GET /metrics` returns Prometheus exposition format |
| **Startup** | Uses `lifespan` async context manager for init/shutdown |
| **Request correlation** | `RequestContextMiddleware` binds `x-request-id` and `traceparent` |
| **Structured logging** | JSON logs via `configure_logging(SERVICE_NAME)` with request context |
| **Tracing** | `init_tracing(SERVICE_NAME)` with OTLP exporter |
| **Error handling** | `register_exception_handlers(app)` with `AppError` envelope |
| **HTTP security** | `configure_http_security(app)` for HTTPS redirect / trusted hosts |
| **Auth guard** | `enforce_safe_auth_configuration()` at startup |

See `docs/architecture/observability_ai_runtime.md` for details.

## Milestone status
Phase 1 (Headless deterministic core + MCP MVP) is **signed off**. `mcp_server` provides a coherent, documented MCP surface participating in the flagship workflow and observability baseline. See `ROADMAP.md` for current phase status.


## Public flagship workflow
This component participates in the **Customer Master Data Stewardship** workflow. See `docs/examples/customer_master_data_stewardship.md`.
