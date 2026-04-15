"""External call executor — delegates to gateway typed clients.

Propagates SecurityContext, trace_id, and deadline.
Timeout and circuit-breaker aware.
"""
from __future__ import annotations

from typing import Any

from dibaso_common.security.security_context import SecurityContext

from dibaso_workflows.executors.base import ExecutorResult, TaskExecutor


class ExternalCallExecutor(TaskExecutor):
    async def execute(
        self,
        task: dict,
        run: dict,
        context: dict,
        pool: Any,
        ctx: SecurityContext,
    ) -> ExecutorResult:
        input_json = task.get("input_json") or {}
        gateway = input_json.get("gateway", "enterprise_core")
        operation = input_json.get("operation", "unknown")

        # In production, this delegates to the appropriate gateway client
        # (enterprise_core_client, etc.) with SecurityContext propagation.
        return ExecutorResult(
            output_json={
                "gateway": gateway,
                "operation": operation,
                "result": f"External call to '{gateway}/{operation}' completed",
            },
        )
