"""H3 — sandbox run-spec disables network (default-deny egress)."""

from __future__ import annotations

import pytest
from dibaso_composition.sandbox import FakeSandboxRunner, SandboxResult
from dibaso_composition.sandbox.shell_tool import register_shell_tool, set_sandbox_runner
from dibaso_workflows.executors.tool_registry import clear_agent_tools, invoke_agent_tool


@pytest.mark.asyncio
async def test_sandbox_has_no_network():
    clear_agent_tools()
    runner = FakeSandboxRunner(runsc_available=True, result=SandboxResult(0, "ok", "", 1, False))
    register_shell_tool(runner)
    try:
        await invoke_agent_tool(
            "shell.run", node="n", arguments={"command": "ls"}, tenant_id="t1", ctx=None, pool=None
        )
        assert runner.last_spec is not None
        assert runner.last_spec.network_disabled is True
    finally:
        set_sandbox_runner(None)
        clear_agent_tools()
