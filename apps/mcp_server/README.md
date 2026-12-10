# mcp_server

**Audience:** humans and AI agents  
**Last reviewed:** 2026-12-08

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
python -m mcp_server.main   # serves asgi_app on :8030
```

Build image:
```bash
docker build -f apps/mcp_server/Dockerfile -t dibaso/mcp-server:local .
```

## Key endpoints
- `/health`
- `/metrics`
- `/mcp` (MCP streamable HTTP, stateless, JSON responses)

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
| `approve_task` | Workflows | Approve a task waiting for approval. **Off by default**, see below |
| `rewind_run` | Workflows | Re-queue a run from a given node (bumps `run_revision`) |
| `add_workflow_comment` | Workflows | Comment on a run's collaboration thread |
| `check_inventory_levels` | Inventory | Check item levels across warehouses |
| `generate_unpaid_invoice_report` | Invoicing | Report unpaid invoices |

See [docs/mcp/tool_catalog.md](../../docs/mcp/tool_catalog.md) for full input/output schemas.

The workflow tools call `dibaso_workflows.control`, the same functions as the
core_api REST routes, so MCP and REST enforce identical invariants. Errors are
returned as `{"error_code", "error", "request_id", "trace_id"}` dicts, never
raised (see `docs/development/error-handling-rules.md` §4).

Auth: the bearer token comes from the HTTP `Authorization` header of the MCP
request; the optional `access_token` tool argument is used only when that header
carries no bearer token. Error messages follow the request's `Accept-Language`.

## Configuration

| Setting | Default | Effect |
|---------|---------|--------|
| `DIBASO_MCP_ALLOW_TASK_APPROVAL` | `0` (off) | Lets `approve_task` approve workflow tasks. While off, it returns `MCP_TASK_APPROVAL_DISABLED`. `list_pending_approvals` reports the state as `approval_via_mcp_enabled`. |
| `DIBASO_AI_CLEARANCE_MODE` | `observe` | `enforce` removes from every tool result the values the caller's zone may not read and lists their columns under `withheld`; `observe` sends the result unchanged. Both modes record the decision in the tenant's audit log. `.env.example` sets `enforce`, so a new installation enforces and an upgraded one observes until its `.env` says otherwise. See [AI data clearance](../../docs/mcp/tool_catalog.md#ai-data-clearance). |
| `DIBASO_AI_LOCAL_MCP_CLIENTS` | empty | Comma-separated OAuth client ids (`azp` claim) of MCP clients whose model runs on the premises. Every other caller is external. |
| `DIBASO_ALLOWED_HOSTS` | empty | Host names accepted by `TrustedHostMiddleware` and by the MCP transport's DNS-rebinding check, in addition to `localhost`/`127.0.0.1`/`[::1]`. Set it to the public MCP host (e.g. `mcp.<domain>`) behind Caddy, or `/mcp` answers 421. |

Set them in the MCP server's environment (`.env` for Docker Compose) or as
the lower-cased name in `settings.toml`. Restart the server after a change.

## Security: approving tasks over MCP is opt-in

> **Read [docs/architecture/mcp_task_approval_gate.md](../../docs/architecture/mcp_task_approval_gate.md)
> before enabling `DIBASO_MCP_ALLOW_TASK_APPROVAL`.**

Every MCP call is made by an AI model. When a client such as Claude Desktop or
an IDE uses a person's token, the server sees that person (`HUMAN`), so an
enabled `approve_task` lets the model approve **as that person**. That includes
cases where it was talked into it by a prompt injection in the data it read.
This would turn the platform's "human decides" step into a model decision, so
the tool fails closed by default.

When enabled, `approve_task` additionally:

- refuses non-`HUMAN` principals (`MCP_TASK_APPROVAL_PRINCIPAL_FORBIDDEN`);
- enforces segregation of duties (`WF_APPROVAL_SELF_APPROVAL_FORBIDDEN`);
- records `channel: "mcp"` on the decision and on the `TASK_APPROVED` event,
  so MCP approvals are identifiable in the audit trail.

Do not remove this gate, flip its default, or add another approving/rejecting
MCP tool without updating the decision record.

A machine-readable catalog is available at [public_catalog.json](public_catalog.json).

## Depends on
- `libs/dibaso_common`, `libs/dibaso_workflows`, `libs/dibaso_collaboration`, `libs/dibaso_examples`
- MCP-compatible clients

## Related docs
- [docs/architecture/mcp_task_approval_gate.md](../../docs/architecture/mcp_task_approval_gate.md): why `approve_task` is opt-in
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
