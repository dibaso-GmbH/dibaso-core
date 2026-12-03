"""H1 — agent_tool bounded tool-calling executor.

Uses the in-process vLLM-compatible mock in ``tool_call`` mode (one tool turn,
then a final content turn) plus a registered ``echo`` tool. No network.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

_TESTKIT_SRC = Path(__file__).resolve().parents[2] / "libs" / "dibaso_testkit" / "src"
if str(_TESTKIT_SRC) not in sys.path:
    sys.path.insert(0, str(_TESTKIT_SRC))

from dibaso_ai_runtime import AIRuntimeService
from dibaso_ai_runtime.testing import provider_from_asgi_app
from dibaso_testkit.vllm_openai_mock import create_vllm_openai_mock_app
from dibaso_workflows.executors.agent_tool import AgentToolExecutor
from dibaso_workflows.executors.tool_registry import (
    ToolSpec,
    clear_agent_tools,
    register_agent_tool,
)


def _service(mode: str = "tool_call") -> AIRuntimeService:
    def _factory(_request):
        app = create_vllm_openai_mock_app(required_api_key="test-key", mode=mode)
        return provider_from_asgi_app(app=app, api_key="test-key", model_name="mock-model")

    return AIRuntimeService(service_name="test-agent-tool", provider_factory=_factory)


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
async def test_loop_calls_tool_and_returns_final():
    executor = AgentToolExecutor(service=_service())
    result = await executor.execute(task=_task(), run={}, context={}, pool=None, ctx=None)

    assert result.output_json is not None
    assert result.output_json["tool_calls_made"] == 1
    # The echo tool was actually invoked.
    assert _calls == [{"value": "ping"}]
    # Full trace is persisted for audit.
    trace = result.output_json["trace"]
    assert len(trace) == 1
    assert trace[0]["tool"] == "echo"
    assert trace[0]["decision"] == "executed"
    assert "input_hash" in trace[0] and "output_hash" in trace[0]
    # The final content turn reflects the fed-back tool result.
    assert "echoed" in result.output_json["text"]
