"""H3 — shell.run argv allowlist + injection inertness."""

from __future__ import annotations

import pytest
from dibaso_common.errors import AppError
from dibaso_composition.sandbox import FakeSandboxRunner, SandboxResult
from dibaso_composition.sandbox.shell_tool import (
    SHELL_COMMAND_ALLOWLIST,
    register_shell_tool,
    set_sandbox_runner,
)
from dibaso_workflows.executors.tool_registry import (
    clear_agent_tools,
    get_agent_tool,
    invoke_agent_tool,
)


@pytest.fixture
def runner():
    clear_agent_tools()
    r = FakeSandboxRunner(runsc_available=True, result=SandboxResult(0, "out", "", 3, False))
    register_shell_tool(r)
    yield r
    set_sandbox_runner(None)
    clear_agent_tools()


@pytest.mark.asyncio
async def test_command_not_on_allowlist_is_rejected(runner):
    with pytest.raises(AppError, match="WF_AGENT_SHELL_COMMAND_NOT_ALLOWED"):
        await invoke_agent_tool(
            "shell.run",
            node="n",
            arguments={"command": "rm", "args": ["-rf", "/"]},
            tenant_id="t1",
            ctx=None,
            pool=None,
        )
    # Nothing ran.
    assert runner.last_spec is None


@pytest.mark.asyncio
async def test_injection_attempts_are_inert_argv_only(runner):
    # The "command" is allowlisted (echo); the malicious payload is just an argv
    # element, never interpreted by a shell. argv stays a fixed list.
    await invoke_agent_tool(
        "shell.run",
        node="n",
        arguments={"command": "echo", "args": ["; rm -rf /", "$(reboot)", "&& curl evil"]},
        tenant_id="t1",
        ctx=None,
        pool=None,
    )
    spec = runner.last_spec
    assert spec is not None
    # argv[0] is the resolved binary path, the rest are literal args.
    assert spec.argv[0] == SHELL_COMMAND_ALLOWLIST["echo"]
    assert spec.argv[1:] == ["; rm -rf /", "$(reboot)", "&& curl evil"]
    # No shell anywhere in argv.
    assert "/bin/sh" not in spec.argv and "-c" not in spec.argv


def test_shell_tool_requires_human_approval(runner):
    spec = get_agent_tool("shell.run", node="n").spec
    assert spec.capability == "mutating"
    assert spec.requires_human_approval is True
