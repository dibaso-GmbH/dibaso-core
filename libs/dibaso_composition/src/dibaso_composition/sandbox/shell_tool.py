"""``shell.run`` agent tool (plan 170 H3) — argv-allowlisted, gVisor-sandboxed.

The LLM proposes a command from a FIXED ALLOWLIST; it runs with NO network, an
ephemeral writable tmp workspace, and hard CPU/mem/PID/time caps inside an
ephemeral gVisor-gated Docker container. argv is executed directly (NEVER a
shell string — no eval/exec, no ``shell=True``, no string interpolation), so
injection attempts (``; rm -rf``, ``$(...)``) are inert.
"""

from __future__ import annotations

from typing import Any

from dibaso_common.errors import AppError
from dibaso_workflows.executors.tool_registry import ToolSpec, register_agent_tool

from dibaso_composition.sandbox import (
    SandboxRunner,
    SandboxRunSpec,
)

# Fixed argv allowlist. Each entry maps the allowlisted command name to the
# absolute binary path inside the sandbox image. Anything not here fails closed.
SHELL_COMMAND_ALLOWLIST: dict[str, str] = {
    "echo": "/bin/echo",
    "cat": "/bin/cat",
    "ls": "/bin/ls",
    "wc": "/usr/bin/wc",
    "head": "/usr/bin/head",
    "sort": "/usr/bin/sort",
}

# Digest-pinned minimal base image (placeholder digest; pinned for real in H4
# infra provisioning). One container per execution, never reused.
SANDBOX_IMAGE = "busybox@sha256:0000000000000000000000000000000000000000000000000000000000000000"

_runner: SandboxRunner | None = None


def set_sandbox_runner(runner: SandboxRunner | None) -> None:
    global _runner
    _runner = runner


def _runner_or_fail() -> SandboxRunner:
    if _runner is None:
        # No runner configured: fail closed.
        raise AppError("WF_AGENT_SHELL_SANDBOX_FAILED", meta={"reason": "no_runner_configured"})
    return _runner


async def _shell_run_handler(*, arguments: dict, tenant_id: str, ctx: Any, pool: Any) -> dict:
    command = arguments.get("command", "")
    args = arguments.get("args") or []
    stdin = arguments.get("stdin")

    if command not in SHELL_COMMAND_ALLOWLIST:
        raise AppError("WF_AGENT_SHELL_COMMAND_NOT_ALLOWED", meta={"command": str(command)})
    if not isinstance(args, list) or not all(isinstance(a, str) for a in args):
        raise AppError(
            "WF_AGENT_SHELL_COMMAND_NOT_ALLOWED",
            meta={"command": str(command), "reason": "non_string_args"},
        )

    binary = SHELL_COMMAND_ALLOWLIST[command]
    argv = [binary, *args]  # argv list — never a shell string.

    runner = _runner_or_fail()
    if not runner.runtime_available():
        # Fail closed — NEVER fall back to the host runc runtime.
        raise AppError("WF_AGENT_SHELL_SANDBOX_FAILED", meta={"reason": "runsc_not_registered"})

    spec = SandboxRunSpec(
        image=SANDBOX_IMAGE, argv=argv, stdin=stdin if isinstance(stdin, str) else None
    )
    result = await runner.run(spec)
    return {
        "exit_code": result.exit_code,
        "stdout_tail": result.stdout_tail,
        "stderr_tail": result.stderr_tail,
        "duration_ms": result.duration_ms,
        "truncated": result.truncated,
    }


SHELL_RUN_SPEC = ToolSpec(
    name="shell.run",
    title="Run an allowlisted shell command in a sandbox",
    description="Run a fixed-allowlist command (argv only) inside an ephemeral gVisor-gated container with no network.",
    input_schema={
        "type": "object",
        "properties": {
            "command": {"type": "string"},
            "args": {"type": "array", "items": {"type": "string"}},
            "stdin": {"type": "string"},
        },
        "required": ["command"],
        "additionalProperties": False,
    },
    output_schema={
        "type": "object",
        "properties": {
            "exit_code": {"type": "integer"},
            "stdout_tail": {"type": "string"},
            "stderr_tail": {"type": "string"},
            "duration_ms": {"type": "integer"},
            "truncated": {"type": "boolean"},
        },
        "required": ["exit_code", "stdout_tail", "stderr_tail", "duration_ms", "truncated"],
    },
    # Shell output is non-deterministic and can have side effects within the
    # sandbox; default to requiring human approval.
    capability="mutating",
    requires_human_approval=True,
)


def register_shell_tool(runner: SandboxRunner | None = None) -> None:
    """Register the ``shell.run`` tool. Optionally inject a sandbox runner.

    If no runner is provided here, one must be set via ``set_sandbox_runner``
    before the tool runs, or it fails closed.
    """
    if runner is not None:
        set_sandbox_runner(runner)
    register_agent_tool(SHELL_RUN_SPEC, _shell_run_handler)
