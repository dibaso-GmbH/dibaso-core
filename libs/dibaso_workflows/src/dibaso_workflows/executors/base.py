"""Base executor ABC."""

from __future__ import annotations

import abc
import json
from dataclasses import dataclass
from typing import Any

from dibaso_common.security.security_context import SecurityContext


@dataclass(frozen=True, slots=True)
class ExecutorResult:
    """Result of a task execution."""

    output_json: dict[str, Any] | None = None
    evidence_ref: str | None = None
    waiting_status: str | None = None  # Set to WAITING_APPROVAL / WAITING_INPUT if task is not done


class TaskExecutor(abc.ABC):
    """Abstract base for task executors."""

    @abc.abstractmethod
    async def execute(
        self,
        task: dict,
        run: dict,
        context: dict,
        pool: Any,
        ctx: SecurityContext,
    ) -> ExecutorResult:
        """Execute a task and return the result."""
        ...


def task_envelope(task: dict) -> dict[str, Any]:
    """The task's canonical ``{task_kind, mapping, run_input, upstream}`` envelope (stored as JSON text or dict)."""
    envelope = task.get("input_json") or {}
    return json.loads(envelope) if isinstance(envelope, str) else envelope
