"""Human form executor — pauses the task for a human decision.

Does NOT execute anything — waits for the ``/submit``, ``/approve`` or
``/reject`` endpoint. When the node's canonical input envelope carries
``mapping.mode == 'approval'`` the task pauses in ``WAITING_APPROVAL`` (an
approval gate that resumes via approve/reject); otherwise it pauses in
``WAITING_INPUT`` (a data-entry form that resumes via submit). The mode
travels in ``input_mapping`` so no DSL change is required.

Auto-approval gate
------------------
When the run input seeds ``auto_approve: true`` (the path used for
non-HITL activations that must still flow through the *same* workflow), an
approval node does not pause. Instead the worker satisfies it deterministically
with a SYSTEM-actor decision so that downstream gateways and the audit trail
behave identically to a human approval. This preserves a single uniform code
path while skipping the human prompt where policy allows it.
"""

from __future__ import annotations

import json
from typing import Any

from dibaso_common.observability import log_call, record_hitl_request
from dibaso_common.security.security_context import SecurityContext

from dibaso_workflows.contracts.statuses import SourceKind, TaskStatus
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
        envelope = task.get("input_json") or {}
        if isinstance(envelope, str):
            envelope = json.loads(envelope)
        mapping = envelope.get("mapping") if isinstance(envelope, dict) else None
        run_input = envelope.get("run_input") if isinstance(envelope, dict) else None
        mode = (mapping or {}).get("mode")
        if mode == "approval":
            if (run_input or {}).get("auto_approve") is True and task.get(
                "source_kind"
            ) == SourceKind.PLATFORM:
                return ExecutorResult(
                    output_json={
                        "decision": "approved",
                        "decided_by": "SYSTEM",
                        "auto": True,
                    }
                )
            record_hitl_request(
                service="dibaso-workflows",
                kind="workflow_task",
                status=TaskStatus.WAITING_APPROVAL.value,
            )
            return ExecutorResult(waiting_status=TaskStatus.WAITING_APPROVAL.value)
        return ExecutorResult(waiting_status=TaskStatus.WAITING_INPUT.value)
