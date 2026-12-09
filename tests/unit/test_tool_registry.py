"""H2 — agent tool registry: register/resolve/clear; capability + approval flags."""

from __future__ import annotations

import pytest
from dibaso_common.errors import AppError
from dibaso_workflows.executors.tool_registry import (
    ToolSpec,
    clear_agent_tools,
    get_agent_tool,
    invoke_agent_tool,
    list_agent_tools,
    register_agent_tool,
)


async def _ok_handler(*, arguments, tenant_id, ctx, pool):
    return {"ok": True}


@pytest.fixture(autouse=True)
def _clean():
    clear_agent_tools()
    yield
    clear_agent_tools()


def test_register_resolve_clear():
    register_agent_tool(ToolSpec(name="t1", input_schema={"type": "object"}), _ok_handler)
    rt = get_agent_tool("t1", node="n")
    assert rt.spec.name == "t1"
    assert {s.name for s in list_agent_tools()} == {"t1"}
    clear_agent_tools()
    assert list_agent_tools() == []


def test_unknown_tool_raises():
    with pytest.raises(AppError, match="WF_AGENT_TOOL_NOT_ALLOWED"):
        get_agent_tool("nope", node="n")


def test_capability_and_approval_surface():
    register_agent_tool(
        ToolSpec(
            name="post",
            input_schema={"type": "object"},
            capability="mutating",
            requires_human_approval=True,
        ),
        _ok_handler,
    )
    spec = get_agent_tool("post", node="n").spec
    assert spec.capability == "mutating"
    assert spec.requires_human_approval is True


@pytest.mark.asyncio
async def test_invoke_validates_output_schema():
    async def _bad(*, arguments, tenant_id, ctx, pool):
        return {"wrong": 1}

    register_agent_tool(
        ToolSpec(
            name="strict",
            input_schema={"type": "object"},
            output_schema={"type": "object", "required": ["ok"]},
        ),
        _bad,
    )
    with pytest.raises(AppError, match="WF_AGENT_OUTPUT_INVALID"):
        await invoke_agent_tool(
            "strict", node="n", arguments={}, tenant_id="t1", ctx=None, pool=None
        )
