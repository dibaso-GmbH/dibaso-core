"""System step executor — deterministic function execution via a registry.

``SystemStepExecutor`` is generic: it does not import domain code. Instead,
domain packages (e.g. ``dibaso_composition``) register deterministic handlers
keyed by a ``purpose`` string, and the job worker wires them up at startup.

A node selects a handler by carrying ``mapping.purpose`` in its canonical
TaskInput envelope (``input_mapping`` on the DSL node). This keeps
``dibaso_workflows`` free of business logic while allowing real work to run.

Handler contract::

    async def handler(*, task_input: dict, pool, ctx) -> dict: ...

where ``task_input`` is the canonical envelope
``{task_kind, mapping, run_input, upstream}``. The returned dict becomes the
task's ``output_json`` and is addressable by downstream gateways via the node
key (e.g. ``static_admission.verdict``). A handler may set a reserved
``waiting_status`` key to pause the task; otherwise the task completes.
"""

from __future__ import annotations

import inspect
import json
from collections.abc import Awaitable, Callable
from typing import Any, Protocol

from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_common.security.security_context import SecurityContext

from dibaso_workflows.contracts.statuses import SourceKind
from dibaso_workflows.executors.base import ExecutorResult, TaskExecutor


class SystemStepHandler(Protocol):
    """Deterministic system-step handler registered by purpose."""

    def __call__(
        self, *, task_input: dict, pool: Any, ctx: SecurityContext
    ) -> Awaitable[dict]:  # pragma: no cover - structural type
        ...


_REGISTRY: dict[str, Callable[..., Awaitable[dict]]] = {}
_PLATFORM_ONLY: set[str] = set()


def register_system_step(
    purpose: str, handler: Callable[..., Awaitable[dict]], *, platform_only: bool = False
) -> None:
    """Register ``handler`` under ``purpose``; ``platform_only`` handlers run in PLATFORM runs only."""
    if not purpose or not isinstance(purpose, str):
        raise AppError("WF_SYSTEM_STEP_PURPOSE_MISSING")
    if not callable(handler):
        raise AppError(
            "WF_SYSTEM_STEP_PURPOSE_UNKNOWN",
            meta={"purpose": purpose, "available": sorted(_REGISTRY)},
        )
    _REGISTRY[purpose] = handler
    if platform_only:
        _PLATFORM_ONLY.add(purpose)
    else:
        _PLATFORM_ONLY.discard(purpose)


def clear_system_steps() -> None:
    """Remove all registered handlers (test helper)."""
    _REGISTRY.clear()
    _PLATFORM_ONLY.clear()


def registered_purposes() -> list[str]:
    """Return the sorted list of registered purposes (diagnostics/tests)."""
    return sorted(_REGISTRY)


class SystemStepExecutor(TaskExecutor):
    @log_call("execute")
    async def execute(
        self,
        task: dict,
        run: dict,
        context: dict,
        pool: Any,
        ctx: SecurityContext,
    ) -> ExecutorResult:
        envelope = task.get("input_json") or {}
        if isinstance(envelope, str):
            envelope = json.loads(envelope)
        mapping = envelope.get("mapping") if isinstance(envelope, dict) else None
        mapping = mapping or {}
        purpose = mapping.get("purpose")
        if not purpose:
            raise AppError(
                "WF_SYSTEM_STEP_PURPOSE_MISSING",
                meta={"node_key": task.get("node_key")},
            )

        handler = _REGISTRY.get(purpose)
        if handler is None:
            raise AppError(
                "WF_SYSTEM_STEP_PURPOSE_UNKNOWN",
                meta={"purpose": purpose, "available": sorted(_REGISTRY)},
            )

        if purpose in _PLATFORM_ONLY and task.get("source_kind") != SourceKind.PLATFORM:
            raise AppError("WF_SYSTEM_STEP_PLATFORM_ONLY", meta={"purpose": purpose})
        result = handler(task_input=envelope, pool=pool, ctx=ctx)
        if inspect.isawaitable(result):
            result = await result
        if not isinstance(result, dict):
            raise AppError(
                "WF_SYSTEM_STEP_PURPOSE_UNKNOWN",
                meta={"purpose": purpose, "available": sorted(_REGISTRY)},
            )

        waiting_status = result.pop("waiting_status", None)
        return ExecutorResult(output_json=result, waiting_status=waiting_status)
