# MCP Resource Catalog

**Audience:** developers, integrators, AI agents  
**Last reviewed:** 2026-03-20

## Purpose

Document all MCP resources exposed by `apps/mcp_server`.

---

## Current resources

No MCP resources are currently registered.

The MCP server exposes **tools** (documented in [tool_catalog.md](tool_catalog.md)) via the streamable HTTP transport. Resource registration is planned for future phases to expose read-only data surfaces such as:

- Tenant configuration
- Extension metadata
- Schema introspection results

---

## Adding resources

When adding MCP resources, follow this pattern:

1. Register the resource in `apps/mcp_server/src/mcp_server/main.py` using `MCPServer`'s `@mcp.resource()` decorator.
2. Document the resource in this file with URI template, description, and output schema.
3. Update `apps/mcp_server/public_catalog.json` with the new resource entry.

## Related docs

- [docs/mcp/README.md](README.md)
- [docs/mcp/tool_catalog.md](tool_catalog.md)
- [docs/mcp/prompt_catalog.md](prompt_catalog.md)
