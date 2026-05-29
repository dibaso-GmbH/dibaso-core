"""H3 — LIVE DockerSandboxRunner test: must fail if runsc is missing.

This test exercises the real DockerSandboxRunner (not FakeSandboxRunner).
It will FAIL (not skip) if runsc is not present or not registered as a Docker runtime.
"""
import asyncio
import pytest
from dibaso_composition.sandbox.runner import DockerSandboxRunner, SandboxRunSpec
from dibaso_composition.sandbox.shell_tool import SHELL_COMMAND_ALLOWLIST, SANDBOX_IMAGE
from dibaso_common.errors import AppError

@pytest.mark.asyncio
async def test_docker_sandboxrunner_runsc_required():
    runner = DockerSandboxRunner()
    # This must fail if runsc is not present/registered (fail-closed)
    assert runner.runtime_available(), (
        "runsc runtime is not registered with Docker. "
        "This is a hard error: gVisor/runsc must be present for live security coverage. "
        "See docs/operations/gvisor_runsc_provisioning.md."
    )
    # Actually run a minimal command in the sandbox
    spec = SandboxRunSpec(
        image=SANDBOX_IMAGE,
        argv=[SHELL_COMMAND_ALLOWLIST["echo"], "live-docker-test"],
    )
    result = await runner.run(spec)
    assert result.exit_code == 0
    assert "live-docker-test" in result.stdout_tail
    assert result.stderr_tail == ""
    assert result.truncated is False
