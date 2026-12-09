"""Agent tool registry (H2) — executor layer, NOT the deterministic zone.

Mirrors the A1 system_step registry and the MCP/OpenAI tool model: a generic,
JSON-schema-described tool registry whose first concrete tools are read-only and
capability-scoped.

A tool is described by a :class:`ToolSpec` (mirroring MCP/OpenAI tool shape) and
backed by an async handler::

    async def handler(*, arguments, tenant_id, ctx, pool) -> dict

The registry validates arguments before invoking a handler and validates the
structured output before returning it to the agent_tool executor (H1).
"""

from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import Any, Literal

from dibaso_common.errors import AppError
from dibaso_common.security.security_context import SecurityContext

log = logging.getLogger("dibaso.workflows.tool_registry")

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
    """Register (or replace) an agent tool by name."""
    _REGISTRY[spec.name] = RegisteredTool(spec=spec, handler=handler)


def get_agent_tool(name: str, *, node: str) -> RegisteredTool:
    """Resolve a registered tool. Fails closed if unknown."""
    tool = _REGISTRY.get(name)
    if tool is None:
        raise AppError(
            "WF_AGENT_TOOL_NOT_ALLOWED",
            meta={"node": node, "tool": name, "reason": "not_registered"},
        )
    return tool


def list_agent_tools() -> list[ToolSpec]:
    return [rt.spec for rt in _REGISTRY.values()]


def clear_agent_tools() -> None:
    _REGISTRY.clear()


def _validate(data: Any, schema: dict[str, Any] | None) -> None:
    if not schema:
        return
    try:
        import jsonschema  # type: ignore

        jsonschema.validate(instance=data, schema=schema)  # type: ignore[arg-type]
        return
    except ModuleNotFoundError:
        pass
    if schema.get("type") == "object":
        if not isinstance(data, dict):
            raise ValueError(f"expected object, got {type(data).__name__}")
        for key in schema.get("required", []):
            if key not in data:
                raise ValueError(f"missing required field: {key}")
    elif schema.get("type") == "array" and not isinstance(data, list):
        raise ValueError(f"expected array, got {type(data).__name__}")


async def invoke_agent_tool(
    name: str,
    *,
    node: str,
    arguments: dict[str, Any],
    tenant_id: str,
    ctx: SecurityContext,
    pool: Any,
) -> dict:
    """Validate args, run the handler, validate the structured output.

    Argument/output validation is enforced here (not in the handler) so every
    tool result is schema-checked before it re-enters the model context.
    """
    tool = get_agent_tool(name, node=node)
    try:
        _validate(arguments, tool.spec.input_schema)
    except Exception as exc:
        raise AppError(
            "WF_AGENT_TOOL_NOT_ALLOWED",
            meta={"node": node, "tool": name, "reason": "invalid_arguments", "detail": str(exc)},
        ) from exc

    result = await tool.handler(arguments=arguments, tenant_id=tenant_id, ctx=ctx, pool=pool)

    try:
        _validate(result, tool.spec.output_schema)
    except Exception as exc:
        raise AppError(
            "WF_AGENT_OUTPUT_INVALID",
            meta={"node": node, "tool": name, "reason": "invalid_tool_output", "detail": str(exc)},
        ) from exc
    return result
