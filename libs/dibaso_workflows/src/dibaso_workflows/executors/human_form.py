"""Human form executor — sets task to WAITING_INPUT.

Does NOT execute anything — waits for /submit endpoint.
Emits collab notification.
"""

from __future__ import annotations
from dibaso_common.observability import log_call

from typing import Any

from dibaso_common.security.security_context import SecurityContext

from dibaso_workflows.executors.base import ExecutorResult, TaskExecutor


class HumanFormExecutor(TaskExecutor):
    @log_call("execute")
    async def execute(
        self,
        task: dict,
        run: dict,
        context: dict,
        pool: Any,
        ctx: SecurityContext,
    ) -> ExecutorResult:
        return ExecutorResult(waiting_status="WAITING_INPUT")
