"""Robot call executor — STUB-ONLY in v1.

The edge_gateway /v1/robotics/dispatch endpoint is not yet implemented.
"""

from __future__ import annotations
from dibaso_common.observability import log_call

from typing import Any

from dibaso_common.security.security_context import SecurityContext

from dibaso_workflows.executors.base import ExecutorResult, TaskExecutor


class RobotCallExecutor(TaskExecutor):
    @log_call("execute")
    async def execute(
        self,
        task: dict,
        run: dict,
        context: dict,
        pool: Any,
        ctx: SecurityContext,
    ) -> ExecutorResult:
        raise NotImplementedError(
            "robot_call executor is a stub in v1 — "
            "edge_gateway /v1/robotics/dispatch is not yet implemented"
        )
