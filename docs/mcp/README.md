# MCP Documentation

**Audience:** developers, integrators, AI agents  
**Last reviewed:** 2026-03-20

## Purpose

This directory documents the Model Context Protocol (MCP) surface exposed by the dibaso framework through `apps/mcp_server`.

## Contents

| File | Description |
|------|-------------|
| [tool_catalog.md](tool_catalog.md) | All registered MCP tools with input/output schemas |
| [resource_catalog.md](resource_catalog.md) | MCP resources exposed by the server |
| [prompt_catalog.md](prompt_catalog.md) | MCP prompts available for LLM integrations |

## Quick reference

The MCP server currently exposes **6 tools**, organized into two domains:

- **Customer Master Data Stewardship** (4 tools) — the public flagship workflow
- **Inventory & Invoicing** (2 tools) — demonstration tools for core ERP capabilities

See [tool_catalog.md](tool_catalog.md) for full schemas.

## Machine-readable catalog

A JSON catalog suitable for programmatic consumption is available at:
`apps/mcp_server/public_catalog.json`

## Related docs

- [apps/mcp_server/README.md](../../apps/mcp_server/README.md)
- [docs/examples/customer_master_data_stewardship.md](../examples/customer_master_data_stewardship.md)
