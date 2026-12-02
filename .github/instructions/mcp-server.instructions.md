---
applyTo: "apps/mcp_server/**,docs/mcp/**"
---
# MCP server (`apps/mcp_server`, port 8030)

Thin MCP bridge over deterministic endpoints; no business truth here. `src/mcp_server/main.py` registers 12 tools:
- Master data: `customer_search`, `customer_preview_create`, `customer_commit_create`, `customer_resolve_duplicate`
- Workflows / HITL: `start_workflow`, `get_workflow_status`, `list_pending_approvals`, `approve_task`, `rewind_run`, `add_workflow_comment`
- Demo: `check_inventory_levels`, `generate_unpaid_invoice_report`

- Schemas live in `docs/mcp/tool_catalog.md` and `apps/mcp_server/public_catalog.json`; any tool change updates both. Internal-only fields never leak to partner-facing tools.
- Workflow tools are thin adapters over `dibaso_workflows.control` and the launcher (shared with core_api REST); never re-implement run, approval or rewind SQL here.
- Tools return `_mcp_error(...)` dicts (`error_code` + localised `error` via `resolve_message()`) and never raise; a guard test rejects raw `{'error': ...}` dicts.
- **`approve_task` is OFF by default** (`DIBASO_MCP_ALLOW_TASK_APPROVAL`, per-deployment opt-in, HUMAN principals only): an MCP call is always an AI model, and with a person's token it approves *as that person*. Never enable it by default, flip the default, move the check, weaken the gate, widen the principal allow-list, or add another approving/rejecting tool (e.g. `reject_task`) without updating [docs/architecture/mcp_task_approval_gate.md](../../docs/architecture/mcp_task_approval_gate.md) and asking the user first.
- Service rules: `apps/mcp_server/README.md`, `apps/mcp_server/AGENT_CHECKLIST.md`.
