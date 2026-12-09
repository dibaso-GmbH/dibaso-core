"""H3 — command exceeding wall budget -> WF_AGENT_SHELL_TIMEOUT, container torn down."""

from __future__ import annotations

import pytest
from dibaso_common.errors import AppError
from dibaso_composition.sandbox import FakeSandboxRunner
from dibaso_composition.sandbox.shell_tool import register_shell_tool, set_sandbox_runner
from dibaso_workflows.executors.tool_registry import clear_agent_tools, invoke_agent_tool


@pytest.mark.asyncio
async def test_timeout_raises_and_tears_down():
    clear_agent_tools()
    runner = FakeSandboxRunner(runsc_available=True, raise_timeout=True)
    register_shell_tool(runner)
    try:
        with pytest.raises(AppError, match="WF_AGENT_SHELL_TIMEOUT"):
            await invoke_agent_tool(
                "shell.run",
                node="n",
                arguments={"command": "cat"},
                tenant_id="t1",
                ctx=None,
                pool=None,
            )
        # Teardown (container removal) ran even on timeout.
        assert runner.removed is True
    finally:
        set_sandbox_runner(None)
        clear_agent_tools()
