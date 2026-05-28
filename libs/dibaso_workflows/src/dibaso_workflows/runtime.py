from __future__ import annotations
"""Core workflow runtime logic — pure functions, no DB, no network.

Computes next tasks, evaluates gateways via CEL, handles retry logic,
and determines run status transitions.

DETERMINISTIC ZONE
------------------
Code in this module is part of the native interpreter deterministic zone.
It MUST NOT import ``random``, ``datetime.now``, ``time.time``, ``uuid.uuid4``,
``httpx``, ``requests``, ``socket``, or ``open``. Non-determinism enters
through explicit :class:`~dibaso_workflows.clock.Clock` and
:class:`~dibaso_workflows.clock.JitterSource` parameters supplied by the
scheduler. See ``libs/dibaso_workflows/src/dibaso_workflows/_sandbox_check.py``
(idea ``sandbox_determinism_rules`` /
``temporal_ideas_imported_to_native``).
"""

from datetime import timedelta
from datetime import datetime
from typing import Any

import celpy
import celpy.celtypes

from dibaso_common.errors import AppError
from dibaso_workflows.clock import Clock, FixedJitter, JitterSource
from dibaso_workflows.contracts.dsl import GatewayNode, RetryPolicy, TaskNode
from dibaso_workflows.contracts.statuses import TaskStatus, WorkflowRunStatus
from dibaso_workflows.compiler import CompiledWorkflow


def compute_next_tasks(
    task_statuses: dict[str, TaskStatus],
    compiled: CompiledWorkflow,
) -> list[str]:
    """Given current task statuses, determine which node_keys are ready to execute.

    A node is ready if all its predecessors (in reverse_adjacency) are COMPLETED
    or APPROVED, and the node itself has not been started yet.
    """
    ready: list[str] = []
    for node_key in compiled.topological_order:
        if node_key in task_statuses:
            continue  # Already has a task instance

        predecessors = compiled.reverse_adjacency.get(node_key, [])
        if not predecessors and node_key == compiled.start_node_key:
            ready.append(node_key)
            continue

        all_predecessors_done = all(
            task_statuses.get(p) in (TaskStatus.COMPLETED, TaskStatus.APPROVED)
            for p in predecessors
        )
        if all_predecessors_done and predecessors:
            ready.append(node_key)
    return ready


def evaluate_gateway(
    gateway: GatewayNode,
    context_json: dict[str, Any],
) -> str | None:
    """Evaluate a CEL expression on a gateway node to determine the next node.

    Returns the next node_key, or None if no condition matches.
    NEVER uses eval() — only cel-python.
    """
    if gateway.gateway_type == "if":
        if not gateway.condition_cel:
            raise AppError("WF_GATEWAY_MISSING_FIELD", meta={"node_key": gateway.node_key, "gw_type": "if", "field": "condition_cel"})
        result = _evaluate_cel(gateway.condition_cel, context_json)
        return str(result) if result else None

    elif gateway.gateway_type == "switch":
        if not gateway.cases:
            raise AppError("WF_GATEWAY_MISSING_FIELD", meta={"node_key": gateway.node_key, "gw_type": "switch", "field": "cases"})
        for case_value, target_node in gateway.cases.items():
            if case_value == "default":
                continue
            cel_expr = gateway.condition_cel or ""
            result = _evaluate_cel(cel_expr, context_json)
            if str(result) == case_value:
                return target_node
        return gateway.cases.get("default")

    elif gateway.gateway_type == "loop":
        if not gateway.loop_condition_cel:
            raise AppError("WF_GATEWAY_MISSING_FIELD", meta={"node_key": gateway.node_key, "gw_type": "loop", "field": "loop_condition_cel"})
        result = _evaluate_cel(gateway.loop_condition_cel, context_json)
        return "continue" if result else "exit"

    return None


def _evaluate_cel(expression: str, context: dict[str, Any]) -> Any:
    """Evaluate a CEL expression against a context dict. Never uses eval()."""
    env = celpy.Environment()
    ast = env.compile(expression)
    prog = env.program(ast)
    activation = {k: celpy.celtypes.StringType(str(v)) for k, v in context.items()}
    return prog.evaluate(activation)


def compute_retry_at(
    retry_policy: RetryPolicy,
    attempt_no: int,
    *,
    now: datetime,
    jitter: JitterSource | None = None,
) -> datetime:
    """Compute next retry time with exponential backoff and jitter.

    Pure function — deterministic for identical (now, jitter) inputs. The
    scheduler is responsible for supplying ``now`` (from a
    :class:`~dibaso_workflows.clock.Clock`) and the ``jitter`` source, and
    for persisting the returned timestamp before the next loop iteration.
    """
    if jitter is None:
        jitter = FixedJitter(0.0)
    interval = min(
        retry_policy.initial_interval_seconds * (retry_policy.backoff_coefficient ** (attempt_no - 1)),
        retry_policy.max_interval_seconds,
    )
    return now + timedelta(seconds=interval + jitter.jitter(interval))


def check_timeout(timeout_at: datetime | None, *, now: datetime) -> bool:
    """Return True if the task has timed out as of ``now``."""
    if timeout_at is None:
        return False
    return now >= timeout_at


def transition_run_status(
    current_status: WorkflowRunStatus,
    task_statuses: dict[str, TaskStatus],
) -> WorkflowRunStatus:
    """Determine the new run status based on all task statuses."""
    if not task_statuses:
        return current_status

    statuses = set(task_statuses.values())

    # If all completed/approved → run completed
    if statuses <= {TaskStatus.COMPLETED, TaskStatus.APPROVED}:
        return WorkflowRunStatus.COMPLETED

    # If any failed and no retries pending → run failed
    if TaskStatus.FAILED in statuses and TaskStatus.RETRY_WAIT not in statuses:
        return WorkflowRunStatus.FAILED

    # If any timed out → run timed out
    if TaskStatus.TIMED_OUT in statuses and TaskStatus.RETRY_WAIT not in statuses:
        return WorkflowRunStatus.TIMED_OUT

    # If any waiting → run matches
    if TaskStatus.WAITING_APPROVAL in statuses:
        return WorkflowRunStatus.WAITING_APPROVAL
    if TaskStatus.WAITING_INPUT in statuses:
        return WorkflowRunStatus.WAITING_INPUT

    # If any running or queued → run is running
    if statuses & {TaskStatus.RUNNING, TaskStatus.QUEUED, TaskStatus.RETRY_WAIT}:
        return WorkflowRunStatus.RUNNING

    return current_status
