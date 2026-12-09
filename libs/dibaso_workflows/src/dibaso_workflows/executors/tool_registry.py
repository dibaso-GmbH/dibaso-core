"""Agent tool registry (executor layer): JSON-schema-described tools whose arguments and outputs are validated around every call.

Handlers are ``async def handler(*, arguments, tenant_id, ctx, pool) -> dict``.
"""

from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import Any, Literal

import jsonschema
from dibaso_common.errors import AppError
from dibaso_common.security.security_context import SecurityContext

ToolHandler = Callable[..., Awaitable[dict]]

Capability = Literal["read_only", "mutating"]


@dataclass(frozen=True, slots=True)
class ToolSpec:
    """JSON-schema-described agent tool (MCP/OpenAI compatible)."""

    name: str
    description: str = ""
    title: str | None = None
    input_schema: dict[str, Any] = field(default_factory=dict)
    output_schema: dict[str, Any] | None = None
    annotations: dict[str, Any] | None = None
    capability: Capability = "read_only"
    requires_human_approval: bool = False
    rate_limit_key: str | None = None


@dataclass(frozen=True, slots=True)
class RegisteredTool:
    spec: ToolSpec
    handler: ToolHandler


_REGISTRY: dict[str, RegisteredTool] = {}


def register_agent_tool(spec: ToolSpec, handler: ToolHandler) -> None:
    _REGISTRY[spec.name] = RegisteredTool(spec=spec, handler=handler)


def get_agent_tool(name: str, *, node: str) -> RegisteredTool:
    """The registered tool; WF_AGENT_TOOL_NOT_ALLOWED if unknown."""
    tool = _REGISTRY.get(name)
    if tool is None:
        raise AppError(
            "WF_AGENT_TOOL_NOT_ALLOWED",
            meta={"node": node, "tool": name, "reason": "not_registered"},
        )
    return tool


def clear_agent_tools() -> None:
    _REGISTRY.clear()


async def invoke_agent_tool(
    name: str,
    *,
    node: str,
    arguments: dict[str, Any],
    tenant_id: str,
    ctx: SecurityContext,
    pool: Any,
) -> dict:
    """Run a tool with its arguments and output checked against its schemas before the model sees the result."""
    tool = get_agent_tool(name, node=node)
    try:
        jsonschema.validate(instance=arguments, schema=tool.spec.input_schema)
    except Exception as exc:
        raise AppError(
            "WF_AGENT_TOOL_NOT_ALLOWED",
            meta={"node": node, "tool": name, "reason": "invalid_arguments", "detail": str(exc)},
        ) from exc

    result = await tool.handler(arguments=arguments, tenant_id=tenant_id, ctx=ctx, pool=pool)

    try:
        if tool.spec.output_schema:
            jsonschema.validate(instance=result, schema=tool.spec.output_schema)
    except Exception as exc:
        raise AppError(
            "WF_AGENT_OUTPUT_INVALID",
            meta={"node": node, "tool": name, "reason": "invalid_tool_output", "detail": str(exc)},
        ) from exc
    return result
