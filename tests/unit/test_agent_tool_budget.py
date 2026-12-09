"""H1 — agent_tool budget cut-off (fail closed)."""

import pytest
from dibaso_common.errors import AppError
from dibaso_workflows.executors.agent_tool import AgentToolExecutor
from dibaso_workflows.executors.tool_registry import (
    ToolSpec,
    clear_agent_tools,
    register_agent_tool,
)


async def _echo_handler(*, arguments, tenant_id, ctx, pool):
    return {"echoed": arguments.get("value", "")}


@pytest.fixture(autouse=True)
def _registry():
    clear_agent_tools()
    register_agent_tool(
        ToolSpec(
            name="echo",
            input_schema={"type": "object", "properties": {"value": {"type": "string"}}},
            output_schema={
                "type": "object",
                "properties": {"echoed": {"type": "string"}},
                "required": ["echoed"],
            },
            capability="read_only",
        ),
        _echo_handler,
    )
    yield
    clear_agent_tools()


@pytest.mark.asyncio
async def test_runaway_loop_is_cut_off_at_max_tool_calls(mock_ai_service):
    executor = AgentToolExecutor(service=mock_ai_service("tool_loop_forever"))
    task = {
        "node_key": "agent",
        "tenant_id": "t1",
        "input_json": {"user": "loop", "provider_alias": "mock", "model_alias": "mock-model"},
        "ai_budget": {"max_tokens": 16, "deadline_ms": 5000},
        "tool_budget": {"max_tool_calls": 3, "max_wall_ms": 60000, "allowed_tools": ["echo"]},
    }
    with pytest.raises(AppError, match="WF_AGENT_TOOL_BUDGET_EXCEEDED"):
        await executor.execute(task=task, run={}, context={}, pool=None, ctx=None)
