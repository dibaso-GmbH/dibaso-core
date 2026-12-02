"""Ephemeral gVisor-gated Docker sandbox (plan 170 H3) — executor/boundary
layer, NOT the deterministic zone.

Untrusted AI-generated commands NEVER run as raw host shell access and NEVER run
in-process in the job_worker. The core architecture is EPHEMERAL DOCKER
CONTAINERS GATED BY gVISOR (the self-hosted default): the worker talks to a
LOCAL Docker daemon, but because standard containers share the host kernel,
every untrusted execution is wrapped with gVisor (``runtime='runsc'``) so the
container's syscalls are intercepted and sandboxed away from the host kernel.

Lifecycle (see plan 170 H3): trigger -> container spawning (digest-pinned
minimal image) -> kernel isolation (runtime='runsc', fail-closed if absent) ->
hard bounding & lockdown (read-only root, single writable tmp mount,
nano_cpus/mem_limit/pids_limit, network_disabled, cap_drop ALL, no-new-
privileges, non-root) -> teardown (capture tail, remove in finally).

The runner is injectable (the :class:`SandboxRunner` Protocol) so unit/contract
tests run WITHOUT Docker via :class:`FakeSandboxRunner`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable

from dibaso_common.errors import AppError


@dataclass(frozen=True, slots=True)
class SandboxRunSpec:
    """The fully-locked-down spec for a single ephemeral sandbox run.

    Every field is an explicit hardening control; the DockerSandboxRunner passes
    these through to the Docker Python SDK. Tests assert against this spec.
    """

    image: str
    argv: list[str]
    runtime: str = "runsc"  # gVisor; fail-closed if not registered.
    network_disabled: bool = True
    read_only: bool = True
    cap_drop: tuple[str, ...] = ("ALL",)
    security_opt: tuple[str, ...] = ("no-new-privileges",)
    user: str = "65534:65534"  # nobody:nogroup, non-root.
    nano_cpus: int = 500_000_000  # 0.5 CPU
    mem_limit: str = "256m"
    pids_limit: int = 64
    workspace_tmp_mount: str = "/workspace"
    wall_ms: int = 10_000
    stdin: str | None = None
    env: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class SandboxResult:
    exit_code: int
    stdout_tail: str
    stderr_tail: str
    duration_ms: int
    truncated: bool


@runtime_checkable
class SandboxRunner(Protocol):
    """Runs a single ephemeral, gVisor-gated container and returns its result."""

    def runtime_available(self) -> bool:
        """True iff the gVisor (``runsc``) runtime is registered with Docker."""
        ...

    async def run(self, spec: SandboxRunSpec) -> SandboxResult: ...


_MAX_TAIL_BYTES = 64 * 1024


def _tail(text: str) -> tuple[str, bool]:
    data = text.encode("utf-8", "replace")
    if len(data) <= _MAX_TAIL_BYTES:
        return text, False
    return data[-_MAX_TAIL_BYTES:].decode("utf-8", "replace"), True


class DockerSandboxRunner:
    """Runs an ephemeral, gVisor-gated Docker container via the Docker SDK.

    Fails closed: if Docker is unreachable OR the ``runsc`` runtime is not
    registered, raises ``WF_AGENT_SHELL_SANDBOX_FAILED`` rather than running on
    the host ``runc`` runtime.
    """

    def __init__(self, *, runtime_name: str = "runsc", docker_client=None) -> None:
        self._runtime_name = runtime_name
        self._client = docker_client

    def _client_or_fail(self):
        if self._client is not None:
            return self._client
        try:
            import docker  # type: ignore

            self._client = docker.from_env()
            return self._client
        except Exception as exc:  # pragma: no cover - requires Docker
            raise AppError(
                "WF_AGENT_SHELL_SANDBOX_FAILED", meta={"reason": "docker_unreachable"}
            ) from exc

    def runtime_available(self) -> bool:
        try:
            client = self._client_or_fail()
            info = client.info()
            runtimes = (info or {}).get("Runtimes") or {}
            return self._runtime_name in runtimes
        except AppError:
            return False
        except Exception:  # pragma: no cover - requires Docker
            return False

    async def run(
        self, spec: SandboxRunSpec
    ) -> SandboxResult:  # pragma: no cover - requires Docker + runsc
        import time

        if not self.runtime_available():
            # Fail closed — NEVER fall back to the host runc runtime.
            raise AppError("WF_AGENT_SHELL_SANDBOX_FAILED", meta={"reason": "runsc_not_registered"})

        client = self._client_or_fail()
        container = None
        started = time.monotonic()
        try:
            container = client.containers.run(
                image=spec.image,
                command=spec.argv,  # argv list — NEVER a shell string.
                runtime=spec.runtime,
                network_disabled=spec.network_disabled,
                read_only=spec.read_only,
                cap_drop=list(spec.cap_drop),
                security_opt=list(spec.security_opt),
                user=spec.user,
                nano_cpus=spec.nano_cpus,
                mem_limit=spec.mem_limit,
                pids_limit=spec.pids_limit,
                tmpfs={spec.workspace_tmp_mount: "rw,size=64m"},
                environment=spec.env,
                detach=True,
            )
            try:
                result = container.wait(timeout=spec.wall_ms / 1000.0)
            except Exception as exc:
                raise AppError("WF_AGENT_SHELL_TIMEOUT", meta={"wall_ms": spec.wall_ms}) from exc
            exit_code = int(result.get("StatusCode", -1))
            stdout = container.logs(stdout=True, stderr=False).decode("utf-8", "replace")
            stderr = container.logs(stdout=False, stderr=True).decode("utf-8", "replace")
            stdout_tail, t1 = _tail(stdout)
            stderr_tail, t2 = _tail(stderr)
            return SandboxResult(
                exit_code=exit_code,
                stdout_tail=stdout_tail,
                stderr_tail=stderr_tail,
                duration_ms=int((time.monotonic() - started) * 1000),
                truncated=t1 or t2,
            )
        finally:
            if container is not None:
                try:
                    container.remove(force=True)
                except Exception:
                    pass


class FakeSandboxRunner:
    """In-memory sandbox runner for unit/contract tests (no Docker).

    Records the run-spec it was given so tests can assert the lockdown config.
    """

    def __init__(
        self,
        *,
        runsc_available: bool = True,
        result: SandboxResult | None = None,
        raise_timeout: bool = False,
    ) -> None:
        self._runsc_available = runsc_available
        self._result = result or SandboxResult(
            exit_code=0, stdout_tail="ok", stderr_tail="", duration_ms=5, truncated=False
        )
        self._raise_timeout = raise_timeout
        self.last_spec: SandboxRunSpec | None = None
        self.removed = False

    def runtime_available(self) -> bool:
        return self._runsc_available

    async def run(self, spec: SandboxRunSpec) -> SandboxResult:
        self.last_spec = spec
        if not self._runsc_available:
            raise AppError("WF_AGENT_SHELL_SANDBOX_FAILED", meta={"reason": "runsc_not_registered"})
        if self._raise_timeout:
            self.removed = True  # teardown still runs in finally
            raise AppError("WF_AGENT_SHELL_TIMEOUT", meta={"wall_ms": spec.wall_ms})
        self.removed = True
        return self._result
