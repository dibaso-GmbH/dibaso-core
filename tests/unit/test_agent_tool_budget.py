"""H1 — agent_tool budget cut-off (fail closed)."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

_TESTKIT_SRC = Path(__file__).resolve().parents[2] / "libs" / "dibaso_testkit" / "src"
if str(_TESTKIT_SRC) not in sys.path:
    sys.path.insert(0, str(_TESTKIT_SRC))

from dibaso_ai_runtime import AIRuntimeService
from dibaso_ai_runtime.testing import provider_from_asgi_app
from dibaso_common.errors import AppError
from dibaso_testkit.vllm_openai_mock import create_vllm_openai_mock_app
from dibaso_workflows.executors.agent_tool import AgentToolExecutor
from dibaso_workflows.executors.tool_registry import (
    ToolSpec,
    clear_agent_tools,
    register_agent_tool,
)


def _service() -> AIRuntimeService:
    def _factory(_request):
        app = create_vllm_openai_mock_app(required_api_key="test-key", mode="tool_loop_forever")
        return provider_from_asgi_app(app=app, api_key="test-key", model_name="mock-model")

    return AIRuntimeService(service_name="test-agent-budget", provider_factory=_factory)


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
async def test_runaway_loop_is_cut_off_at_max_tool_calls():
    executor = AgentToolExecutor(service=_service())
    task = {
        "node_key": "agent",
        "tenant_id": "t1",
        "input_json": {"user": "loop", "provider_alias": "mock", "model_alias": "mock-model"},
        "ai_budget": {"max_tokens": 16, "deadline_ms": 5000},
        "tool_budget": {"max_tool_calls": 3, "max_wall_ms": 60000, "allowed_tools": ["echo"]},
    }
    with pytest.raises(AppError, match="WF_AGENT_TOOL_BUDGET_EXCEEDED"):
        await executor.execute(task=task, run={}, context={}, pool=None, ctx=None)
