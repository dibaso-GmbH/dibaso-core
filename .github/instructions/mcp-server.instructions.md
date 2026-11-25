---
applyTo: "apps/mcp_server/**,docs/mcp/**"
---
# MCP server (`apps/mcp_server`, port 8030)

A thin MCP bridge over deterministic endpoints. Business truth does not live here. It registers 12 tools in `src/mcp_server/main.py`:
- Master data: `customer_search`, `customer_preview_create`, `customer_commit_create`, `customer_resolve_duplicate`
- Workflows / HITL: `start_workflow`, `get_workflow_status`, `list_pending_approvals`, `approve_task`, `rewind_run`, `add_workflow_comment`
- Demo: `check_inventory_levels`, `generate_unpaid_invoice_report`

Full schemas: `docs/mcp/tool_catalog.md` and `apps/mcp_server/public_catalog.json`. If you add or change a tool, update both. Internal-only fields must never leak to partner-facing tools.

- Workflow tools are thin adapters over `dibaso_workflows.control` and the launcher, which are shared with the core_api REST routes. Never re-implement run, approval or rewind SQL in the MCP server.
- Tools return `_mcp_error(...)` dicts (`error_code` + localised `error`, via `resolve_message()`) and never raise. A guard test rejects raw `{'error': ...}` dicts.
- **`approve_task` is OFF by default** (`DIBASO_MCP_ALLOW_TASK_APPROVAL`, opt-in per deployment; HUMAN principals only). An MCP call is always an AI model, and with a person's token it would approve *as that person*. Never enable it by default, flip the default, move the check, weaken the gate, widen the principal allow-list, or add another MCP tool that approves/rejects on a human's behalf (e.g. `reject_task`) without updating [docs/architecture/mcp_task_approval_gate.md](../../docs/architecture/mcp_task_approval_gate.md) and asking the user first.
- Service rules: `apps/mcp_server/README.md` and `apps/mcp_server/AGENT_CHECKLIST.md`.
