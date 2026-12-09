"""H3 — DockerSandboxRunner lockdown config + fail-closed without runsc."""

from __future__ import annotations

import pytest
from dibaso_common.errors import AppError
from dibaso_composition.sandbox import FakeSandboxRunner, SandboxResult
from dibaso_composition.sandbox.shell_tool import register_shell_tool, set_sandbox_runner
from dibaso_workflows.executors.tool_registry import clear_agent_tools, invoke_agent_tool


@pytest.fixture(autouse=True)
def _clean():
    clear_agent_tools()
    yield
    set_sandbox_runner(None)
    clear_agent_tools()


@pytest.mark.asyncio
async def test_run_spec_is_fully_locked_down():
    runner = FakeSandboxRunner(runsc_available=True, result=SandboxResult(0, "ok", "", 2, False))
    register_shell_tool(runner)
    await invoke_agent_tool(
        "shell.run",
        node="n",
        arguments={"command": "echo", "args": ["hi"]},
        tenant_id="t1",
        ctx=None,
        pool=None,
    )

    spec = runner.last_spec
    assert spec is not None
    assert spec.runtime == "runsc"
    assert spec.network_disabled is True
    assert spec.read_only is True
    assert spec.cap_drop == ("ALL",)
    assert "no-new-privileges" in spec.security_opt
    assert spec.user != "root" and spec.user != "0:0"
    assert spec.nano_cpus > 0
    assert spec.mem_limit
    assert spec.pids_limit > 0


@pytest.mark.asyncio
async def test_missing_runsc_fails_closed():
    runner = FakeSandboxRunner(runsc_available=False)
    register_shell_tool(runner)
    with pytest.raises(AppError, match="WF_AGENT_SHELL_SANDBOX_FAILED"):
        await invoke_agent_tool(
            "shell.run",
            node="n",
            arguments={"command": "echo", "args": ["hi"]},
            tenant_id="t1",
            ctx=None,
            pool=None,
        )
