# mcp_server — AGENT CHECKLIST

**Audience:** AI agents first, humans second  
**Last reviewed:** 2026-11-23

## Purpose

Guard rails and mandatory checks for changes to mcp_server — the Model Context Protocol surface exposing deterministic tools to external AI clients and IDEs.

## Read before changing anything
- `README.md`
- `apps/mcp_server/README.md`
- `AGENT_CHECKLIST_INDEX.md`
- `docs/architecture/mcp_task_approval_gate.md`, before touching `approve_task`,
  `DIBASO_MCP_ALLOW_TASK_APPROVAL`, or adding any tool that approves, rejects or
  otherwise decides on a human's behalf

## Required outputs for non-trivial changes
- update MCP tool docs and tests when tool shape changes: `docs/mcp/tool_catalog.md`
  **and** `apps/mcp_server/public_catalog.json`
- register a tool with `@tool`, never `@mcp.tool()`: it clears the result for
  the caller's zone
- every output property in `public_catalog.json` carries `x-column` (the column
  it comes from) or `x-classification`; without it the AI data clearance
  withholds the value and `tests/test_mcp_clearance.py` fails
- workflow tools must call `dibaso_workflows.control` / the launcher. Do not
  re-implement run, approval or rewind SQL in the MCP server.
- return errors via `_mcp_error(...)` (`error_code` + localised `error`); never
  return a raw `{'error': ...}` dict or raise out of a tool
- keep auth expectations explicit
- update examples if transport/endpoint behavior changes

## Validation steps
- `.venv/bin/python -m pytest apps/mcp_server/tests -q`
- `.venv/bin/python -m pytest tests/integration/test_mcp_workflow_tools_integration.py -q` (Docker)
- `pytest tests/unit tests/integration -k mcp -v`
- `docker compose -f compose/docker-compose.yml config --quiet`
- `docker compose -f compose/docker-compose.yml --profile full config --quiet`

## Stop conditions
- **Stop** if you cannot determine the current MCP tool contract shape.
- **Stop** if tool contract changes would break existing MCP clients without a documented migration.
- **Stop** if auth context bypass is required to make a test pass.
- **Stop** if transport/endpoint behavior changes without updating `apps/mcp_server/README.md`.

## Required docs/artifacts to update
- `apps/mcp_server/README.md` — if tool shapes or transport behavior change
- Example docs under `docs/examples/` — if MCP-exposed example behavior changes
- `AGENT_CHECKLIST_INDEX.md` — if new checklist files are created

## Never do this
- put final business truth in the MCP server
- bypass backend auth context
- change tool contracts silently
- enable task approval by default, flip the default of
  `DIBASO_MCP_ALLOW_TASK_APPROVAL`, move its check after auth/DB access, or widen
  `_MCP_APPROVER_PRINCIPAL_TYPES` beyond `HUMAN` without updating
  `docs/architecture/mcp_task_approval_gate.md` and getting explicit human sign-off
- add a `reject_task` (or any other deciding) MCP tool without putting it behind
  the same gate

## Observability requirements
- This service must use `RequestContextMiddleware` for request correlation.
- All endpoints must be reachable via \`/metrics\` and \`/health\`.
- Use \`start_named_span\` for domain-level operations (DB queries, tool calls).
- Never add high-cardinality labels (tenant_id, principal_id) to metrics.
- Apply \`redact_value\`/\`redact_mapping\` before logging or tracing sensitive fields.
- See \`docs/architecture/observability_ai_runtime.md\` for full contract.

## Cross-cutting rules (apply to all Python components)
- **Error handling:** Use `AppError("ERROR_CODE")` — never `HTTPException`. Codes must exist in both `en.json` and `de.json`. See `docs/development/error-handling-rules.md`.
- **Localisation:** Use `dibaso_common.locale.formatters` for user-facing dates, numbers, currency — never raw `.isoformat()` or `str()`. See `docs/development/localisation.md`.
- **Security:** Never use `eval()` or `exec()`. Notifications flow through `collab.notification_event` → inbox → job_worker.
- **CI:** All PRs must pass required checks. See `docs/development/GITHUB_ACTIONS_DEVOPS_HOWTO.md` for the check mapping.

## Related docs

- `apps/mcp_server/README.md`
- `docs/architecture/mcp_task_approval_gate.md`
- `docs/development/error-handling-rules.md`
- `docs/development/localisation.md`
- `AGENT_CHECKLIST_INDEX.md`
