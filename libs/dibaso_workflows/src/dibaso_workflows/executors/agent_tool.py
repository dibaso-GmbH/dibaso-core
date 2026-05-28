"""Agent tool executor — not yet implemented in native runtime.

The native compiler rejects ``agent_tool`` at compile time (N4) so a real
workflow never reaches this code path. This stub remains as defense in
depth: if a definition somehow bypasses the compiler, the executor still
fails loudly with :class:`AppError` instead of fabricating success.
"""

from __future__ import annotations
from dibaso_common.observability import log_call

from typing import Any

from dibaso_common.errors import AppError
from dibaso_common.security.security_context import SecurityContext

from dibaso_workflows.executors.base import ExecutorResult, TaskExecutor


class AgentToolExecutor(TaskExecutor):
    @log_call("execute")
    async def execute(
        self,
        task: dict,
        run: dict,
        context: dict,
        pool: Any,
        ctx: SecurityContext,
    ) -> ExecutorResult:
        raise AppError(
            "WF_TASK_KIND_UNSUPPORTED",
            meta={
                "kind": "agent_tool",
                "node": task.get("node_key", "<unknown>"),
                "supported": "human_form,ai_step,system_step",
            },
        )
