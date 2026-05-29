"""H1 — agent_tool allowlist guard (fail closed, nothing executed).

A model that requests a tool which is NOT in ``allowed_tools`` must raise
WF_AGENT_TOOL_NOT_ALLOWED before any handler runs. Uses a tiny fake runtime
service so the disallowed tool name is fully under test control.
"""
from __future__ import annotations

import pytest

from dibaso_ai_runtime import AIChatResponse, AIToolCall, AIUsage
from dibaso_common.errors import AppError

from dibaso_workflows.executors.agent_tool import AgentToolExecutor
from dibaso_workflows.executors.tool_registry import (
    ToolSpec,
    clear_agent_tools,
    register_agent_tool,
)

_executed: list[str] = []


async def _echo_handler(*, arguments, tenant_id, ctx, pool):
    _executed.append("echo")
    return {"echoed": arguments.get("value", "")}


class _FakeService:
    """Returns one tool_call for a tool the executor never advertised."""

    async def chat(self, request):
        return AIChatResponse(
            provider_alias=request.provider_alias,
            model_alias=request.model_alias,
            content="",
            usage=AIUsage(),
            tool_calls=[AIToolCall(id="c1", name="rm_rf", arguments_json="{}")],
            finish_reason="tool_calls",
        )


@pytest.fixture(autouse=True)
def _registry():
    clear_agent_tools()
    _executed.clear()
    register_agent_tool(
        ToolSpec(name="echo", input_schema={"type": "object"}, capability="read_only"),
        _echo_handler,
    )
    yield
    clear_agent_tools()


@pytest.mark.asyncio
async def test_disallowed_tool_is_rejected_and_nothing_runs():
    executor = AgentToolExecutor(service=_FakeService())
    task = {
        "node_key": "agent",
        "tenant_id": "t1",
        "input_json": {"user": "go", "provider_alias": "mock", "model_alias": "mock-model"},
        "ai_budget": {"max_tokens": 16, "deadline_ms": 5000},
        "tool_budget": {"max_tool_calls": 8, "max_wall_ms": 60000, "allowed_tools": ["echo"]},
    }
    with pytest.raises(AppError, match="WF_AGENT_TOOL_NOT_ALLOWED"):
        await executor.execute(task=task, run={}, context={}, pool=None, ctx=None)
    assert _executed == []
