# MCP Documentation

**Audience:** developers, integrators, AI agents  
**Last reviewed:** 2026-11-23

## Purpose

This directory documents the Model Context Protocol (MCP) surface exposed by the dibaso framework through `apps/mcp_server`.

## Contents

| File | Description |
|------|-------------|
| [tool_catalog.md](tool_catalog.md) | All registered MCP tools with input/output schemas |
| [resource_catalog.md](resource_catalog.md) | MCP resources exposed by the server |
| [prompt_catalog.md](prompt_catalog.md) | MCP prompts available for LLM integrations |

## Quick reference

The MCP server currently exposes **12 tools**, organized into three domains:

- **Customer Master Data Stewardship** (4 tools): the public flagship workflow
- **Workflow orchestration** (6 tools): start, inspect, approve, rewind and comment on workflow runs
- **Inventory & Invoicing** (2 tools): demonstration tools for core ERP capabilities

> 🔒 **`approve_task` is off by default.** AI clients can list pending approvals,
> but approving requires the operator setting `DIBASO_MCP_ALLOW_TASK_APPROVAL=1`.
> Rationale and how to enable safely:
> [docs/architecture/mcp_task_approval_gate.md](../architecture/mcp_task_approval_gate.md).

See [tool_catalog.md](tool_catalog.md) for full schemas.

## Machine-readable catalog

A JSON catalog suitable for programmatic consumption is available at:
`apps/mcp_server/public_catalog.json`

## Related docs

- [docs/architecture/mcp_task_approval_gate.md](../architecture/mcp_task_approval_gate.md)
- [apps/mcp_server/README.md](../../apps/mcp_server/README.md)
- [docs/examples/customer_master_data_stewardship.md](../examples/customer_master_data_stewardship.md)
