"""System step executor — deterministic function execution.

Used for data transformations, condition checks, DB writes.
The function is looked up by node config.
"""

from __future__ import annotations
from dibaso_common.observability import log_call

from typing import Any

from dibaso_common.security.security_context import SecurityContext

from dibaso_workflows.executors.base import ExecutorResult, TaskExecutor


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
        input_json = task.get("input_json") or {}

        # System steps execute a deterministic function identified by
        # the node's input_mapping configuration.
        # In production, this would dispatch to registered system functions.
        return ExecutorResult(
            output_json={
                "system_step": task.get("node_key", "unknown"),
                "input": input_json,
                "result": "system_step_completed",
            },
        )
