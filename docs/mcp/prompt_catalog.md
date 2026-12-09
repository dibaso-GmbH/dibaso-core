# MCP Prompt Catalog

**Audience:** developers, integrators, AI agents  
**Last reviewed:** 2026-03-20

## Purpose

Document all MCP prompts exposed by `apps/mcp_server`.

---

## Current prompts

No MCP prompts are currently registered.

The MCP server currently exposes **tools** only (documented in [tool_catalog.md](tool_catalog.md)). Prompt registration is planned for future phases to provide pre-built LLM prompt templates such as:

- Customer data stewardship workflow guidance
- Extension activation instructions
- Report generation templates

---

## Adding prompts

When adding MCP prompts, follow this pattern:

1. Register the prompt in `apps/mcp_server/src/mcp_server/main.py` using `MCPServer`'s `@mcp.prompt()` decorator.
2. Document the prompt in this file with name, description, arguments, and example output.
3. Update `apps/mcp_server/public_catalog.json` with the new prompt entry.

## Related docs

- [docs/mcp/README.md](README.md)
- [docs/mcp/tool_catalog.md](tool_catalog.md)
- [docs/mcp/resource_catalog.md](resource_catalog.md)
