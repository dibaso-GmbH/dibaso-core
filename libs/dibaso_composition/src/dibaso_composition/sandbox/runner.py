"""Ephemeral gVisor-gated Docker sandbox (plan 170 H3), executor layer, not the deterministic zone."""

import contextlib
from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable

from dibaso_common.errors import AppError


@dataclass(frozen=True, slots=True)
class SandboxRunSpec:
    """The fully-locked-down spec for a single ephemeral sandbox run."""

    image: str
    argv: list[str]
    runtime: str = "runsc"
    network_disabled: bool = True
    read_only: bool = True
    cap_drop: tuple[str, ...] = ("ALL",)
    security_opt: tuple[str, ...] = ("no-new-privileges",)
    user: str = "65534:65534"
    nano_cpus: int = 500_000_000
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
    """Runs an ephemeral, gVisor-gated Docker container via the Docker SDK."""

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
            raise AppError("WF_AGENT_SHELL_SANDBOX_FAILED", meta={"reason": "runsc_not_registered"})

        client = self._client_or_fail()
        container = None
        started = time.monotonic()
        try:
            container = client.containers.run(
                image=spec.image,
                command=spec.argv,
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
                with contextlib.suppress(Exception):
                    container.remove(force=True)


class FakeSandboxRunner:
    """In-memory sandbox runner for unit/contract tests (no Docker)."""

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
            self.removed = True
            raise AppError("WF_AGENT_SHELL_TIMEOUT", meta={"wall_ms": spec.wall_ms})
        self.removed = True
        return self._result
