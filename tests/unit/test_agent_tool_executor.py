"""H1 — agent_tool bounded tool-calling executor.

Uses the in-process vLLM-compatible mock in ``tool_call`` mode (one tool turn,
then a final content turn) plus a registered ``echo`` tool. No network.
"""

import pytest
from dibaso_workflows.executors.agent_tool import AgentToolExecutor
from dibaso_workflows.executors.tool_registry import (
    ToolSpec,
    clear_agent_tools,
    register_agent_tool,
)

_calls: list[dict] = []


async def _echo_handler(*, arguments, tenant_id, ctx, pool):
    _calls.append(dict(arguments))
    return {"echoed": arguments.get("value", "")}


@pytest.fixture(autouse=True)
def _registry():
    clear_agent_tools()
    _calls.clear()
    register_agent_tool(
        ToolSpec(
            name="echo",
            description="echo a value back",
            input_schema={
                "type": "object",
                "properties": {"value": {"type": "string"}},
                "required": ["value"],
            },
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


def _task(**budget_over):
    tb = {"max_tool_calls": 8, "max_wall_ms": 60000, "allowed_tools": ["echo"]}
    tb.update(budget_over)
    return {
        "node_key": "agent",
        "tenant_id": "tenant-1",
        "input_json": {"user": "echo ping", "provider_alias": "mock", "model_alias": "mock-model"},
        "ai_budget": {"max_tokens": 64, "deadline_ms": 5000},
        "tool_budget": tb,
    }


@pytest.mark.asyncio
async def test_loop_calls_tool_and_returns_final(mock_ai_service):
    executor = AgentToolExecutor(service=mock_ai_service("tool_call"))
    result = await executor.execute(task=_task(), run={}, context={}, pool=None, ctx=None)

    assert result.output_json is not None
    assert result.output_json["tool_calls_made"] == 1
    assert _calls == [{"value": "ping"}]
    trace = result.output_json["trace"]
    assert len(trace) == 1
    assert trace[0]["tool"] == "echo"
    assert trace[0]["decision"] == "executed"
    assert "input_hash" in trace[0] and "output_hash" in trace[0]
    assert "echoed" in result.output_json["text"]
