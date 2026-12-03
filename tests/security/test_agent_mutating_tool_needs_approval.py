"""H2 — an agent that requests a mutating tool cannot execute it inline.

A capability='mutating' / requires_human_approval tool requested by the model
must NOT run inline; the executor fails closed (the LLM proposes, a human
decides). The handler is never invoked.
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

_ran: list[str] = []


async def _post_handler(*, arguments, tenant_id, ctx, pool):
    _ran.append("post")
    return {"ok": True}


class _FakeService:
    async def chat(self, request):
        return AIChatResponse(
            provider_alias=request.provider_alias,
            model_alias=request.model_alias,
            content="",
            usage=AIUsage(),
            tool_calls=[AIToolCall(id="c1", name="post_message", arguments_json="{}")],
            finish_reason="tool_calls",
        )


@pytest.fixture(autouse=True)
def _registry():
    clear_agent_tools()
    _ran.clear()
    register_agent_tool(
        ToolSpec(
            name="post_message",
            input_schema={"type": "object"},
            capability="mutating",
            requires_human_approval=True,
        ),
        _post_handler,
    )
    yield
    clear_agent_tools()


@pytest.mark.asyncio
async def test_mutating_tool_cannot_run_inline():
    executor = AgentToolExecutor(service=_FakeService())
    task = {
        "node_key": "agent",
        "tenant_id": "t1",
        "input_json": {"user": "post it", "provider_alias": "mock", "model_alias": "mock-model"},
        "ai_budget": {"max_tokens": 16, "deadline_ms": 5000},
        "tool_budget": {
            "max_tool_calls": 8,
            "max_wall_ms": 60000,
            "allowed_tools": ["post_message"],
        },
    }
    with pytest.raises(AppError, match="WF_AGENT_TOOL_NOT_ALLOWED"):
        await executor.execute(task=task, run={}, context={}, pool=None, ctx=None)
    assert _ran == []
