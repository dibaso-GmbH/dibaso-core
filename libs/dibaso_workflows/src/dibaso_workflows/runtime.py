"""Core workflow runtime logic: readiness, CEL gateways, retry timing and run status, as pure functions.

DETERMINISTIC ZONE
------------------
Code in this module is part of the native interpreter deterministic zone.
It MUST NOT import ``random``, ``datetime.now``, ``time.time``, ``uuid.uuid4``,
``httpx``, ``requests``, ``socket``, or ``open``. Non-determinism enters
through explicit :class:`~dibaso_workflows.clock.Clock` and
:class:`~dibaso_workflows.clock.JitterSource` parameters supplied by the
scheduler. See ``libs/dibaso_workflows/src/dibaso_workflows/_sandbox_check.py``.
"""

from datetime import datetime, timedelta
from typing import Any

import celpy
import celpy.celtypes
from dibaso_common.errors import AppError

from dibaso_workflows.clock import FixedJitter, JitterSource
from dibaso_workflows.compiler import CompiledWorkflow
from dibaso_workflows.contracts.dsl import Edge, GatewayNode, RetryPolicy, TaskNode
from dibaso_workflows.contracts.statuses import TaskStatus, WorkflowRunStatus

_SATISFIED_STATUSES = (TaskStatus.COMPLETED, TaskStatus.APPROVED, TaskStatus.REJECTED)
_GATEWAY_REQUIRED_FIELD = {"if": "condition_cel", "switch": "cases", "loop": "loop_condition_cel"}


def compute_next_tasks(
    task_statuses: dict[str, TaskStatus], compiled: CompiledWorkflow
) -> list[str]:
    """Gateway-naive readiness for the replayer: unstarted nodes whose predecessors all COMPLETED/APPROVED."""
    ready: list[str] = []
    for node_key in compiled.topological_order:
        if node_key in task_statuses:
            continue
        predecessors = compiled.reverse_adjacency.get(node_key, [])
        if predecessors:
            done = (TaskStatus.COMPLETED, TaskStatus.APPROVED)
            if all(task_statuses.get(p) in done for p in predecessors):
                ready.append(node_key)
        elif node_key == compiled.start_node_key:
            ready.append(node_key)
    return ready


def forward_reached(
    task_statuses: dict[str, TaskStatus],
    compiled: CompiledWorkflow,
    gateway_decisions: dict[str, str],
) -> set[str]:
    """Nodes on live paths (past satisfied tasks, along decided gateway branches), iterated to a fixpoint for loops."""
    reached = {compiled.start_node_key}
    size = 0
    while size != len(reached):
        size = len(reached)
        for node_key in compiled.topological_order:
            if node_key not in reached:
                continue
            if isinstance(compiled.nodes[node_key], GatewayNode):
                if (chosen := gateway_decisions.get(node_key)) is not None:
                    reached.add(chosen)
            elif task_statuses.get(node_key) in _SATISFIED_STATUSES:
                reached.update(compiled.adjacency.get(node_key, []))
    return reached


def compute_ready_tasks(
    task_statuses: dict[str, TaskStatus],
    compiled: CompiledWorkflow,
    gateway_decisions: dict[str, str] | None = None,
) -> list[str]:
    """Unstarted, reached TaskNodes with a live in-edge whose live task predecessors are all satisfied."""
    gateway_decisions = gateway_decisions or {}
    reached = forward_reached(task_statuses, compiled, gateway_decisions)
    ready: list[str] = []
    for node_key in compiled.topological_order:
        if (
            not isinstance(compiled.nodes[node_key], TaskNode)
            or node_key in task_statuses
            or node_key not in reached
        ):
            continue
        predecessors = compiled.reverse_adjacency.get(node_key, [])
        live = False
        satisfied = True
        for pred in predecessors:
            if isinstance(compiled.nodes[pred], GatewayNode):
                live = live or gateway_decisions.get(pred) == node_key
            elif pred in reached:
                live = True
                satisfied = satisfied and task_statuses.get(pred) in _SATISFIED_STATUSES
        if not predecessors or (live and satisfied):
            ready.append(node_key)
    return ready


def select_gateway_branch(
    gateway: GatewayNode, outgoing_edges: list[Edge], context_json: dict[str, Any]
) -> str | None:
    """Target of the first ``if``/``switch`` out-edge whose CEL condition holds, else of the unconditioned edge."""
    if gateway.gateway_type not in ("if", "switch"):
        return None
    fallback: str | None = None
    for edge in outgoing_edges:
        if edge.condition_cel is None:
            fallback = edge.to_node
        elif _evaluate_cel(edge.condition_cel, context_json):
            return edge.to_node
    return fallback


def _can_reach(compiled: CompiledWorkflow, start: str, target: str) -> bool:
    seen: set[str] = set()
    stack = [start]
    while stack:
        node = stack.pop()
        if node == target:
            return True
        if node not in seen:
            seen.add(node)
            stack.extend(compiled.adjacency.get(node, []))
    return False


def loop_continue_exit_targets(
    compiled: CompiledWorkflow, gateway_key: str
) -> tuple[str | None, str | None]:
    """A loop gateway's (continue, exit) targets: the out-edge that leads back to it, and the one that does not."""
    continue_target = exit_target = None
    for to_node in compiled.adjacency.get(gateway_key, []):
        if _can_reach(compiled, to_node, gateway_key):
            continue_target = to_node
        else:
            exit_target = to_node
    return continue_target, exit_target


def loop_body_task_nodes(compiled: CompiledWorkflow, gateway_key: str) -> list[str]:
    """TaskNodes on the cycle through a loop gateway, in topological order."""
    continue_target, _ = loop_continue_exit_targets(compiled, gateway_key)
    if continue_target is None:
        return []
    return [
        k
        for k in compiled.topological_order
        if isinstance(compiled.nodes[k], TaskNode)
        and _can_reach(compiled, continue_target, k)
        and _can_reach(compiled, k, gateway_key)
    ]


def evaluate_gateway(gateway: GatewayNode, context_json: dict[str, Any]) -> str | None:
    """Next node of an ``if``/``switch`` gateway (None if no match), or ``"continue"``/``"exit"`` for a loop."""
    field = _GATEWAY_REQUIRED_FIELD[gateway.gateway_type]
    if not getattr(gateway, field):
        raise AppError(
            "WF_GATEWAY_MISSING_FIELD",
            meta={"node_key": gateway.node_key, "gw_type": gateway.gateway_type, "field": field},
        )
    if gateway.gateway_type == "if":
        result = _evaluate_cel(gateway.condition_cel, context_json)
        return str(result) if result else None
    if gateway.gateway_type == "loop":
        return "continue" if _evaluate_cel(gateway.loop_condition_cel, context_json) else "exit"
    cases = {value: target for value, target in gateway.cases.items() if value != "default"}
    if cases:
        result = str(_evaluate_cel(gateway.condition_cel or "", context_json))
        if result in cases:
            return cases[result]
    return gateway.cases.get("default")


def _cel_sum(items: Any) -> Any:
    """CEL ``sum()`` over a numeric list (CEL has no reduce), for loop accumulation."""
    total: float = 0
    all_int = True
    for value in items:
        if isinstance(value, bool):
            raise celpy.CELEvalError("sum: boolean element is not numeric")
        if isinstance(value, celpy.celtypes.IntType):
            total += int(value)
        elif isinstance(value, (celpy.celtypes.DoubleType, int, float)):
            total += float(value)
            all_int = False
        else:
            raise celpy.CELEvalError(f"sum: non-numeric element {value!r}")
    return celpy.celtypes.IntType(int(total)) if all_int else celpy.celtypes.DoubleType(total)


def _evaluate_cel(expression: str, context: dict[str, Any]) -> Any:
    """Evaluate CEL over a JSON context converted to typed CEL values; never ``eval()``."""
    env = celpy.Environment()
    prog = env.program(env.compile(expression), functions={"sum": _cel_sum})
    try:
        result = prog.evaluate({k: celpy.json_to_cel(v) for k, v in context.items()})
    except celpy.CELEvalError as exc:
        result = exc
    if isinstance(result, celpy.CELEvalError):
        raise AppError(
            "WF_CEL_EVALUATION_FAILED", meta={"expression": expression, "detail": str(result)}
        ) from result
    return result


def compute_retry_at(
    retry_policy: RetryPolicy,
    attempt_no: int,
    *,
    now: datetime,
    jitter: JitterSource | None = None,
) -> datetime:
    """Exponential backoff from ``now`` plus jitter; the scheduler supplies and persists both."""
    interval = min(
        retry_policy.initial_interval_seconds
        * (retry_policy.backoff_coefficient ** (attempt_no - 1)),
        retry_policy.max_interval_seconds,
    )
    return now + timedelta(seconds=interval + (jitter or FixedJitter(0.0)).jitter(interval))


def check_timeout(timeout_at: datetime | None, *, now: datetime) -> bool:
    return timeout_at is not None and now >= timeout_at


def transition_run_status(
    current_status: WorkflowRunStatus, task_statuses: dict[str, TaskStatus]
) -> WorkflowRunStatus:
    """Run status implied by its task statuses; a REJECTED gate fails the run once nothing is active."""
    statuses = set(task_statuses.values())
    retrying = TaskStatus.RETRY_WAIT in statuses
    if not statuses:
        return current_status
    if statuses <= {TaskStatus.COMPLETED, TaskStatus.APPROVED}:
        return WorkflowRunStatus.COMPLETED
    if TaskStatus.FAILED in statuses and not retrying:
        return WorkflowRunStatus.FAILED
    if TaskStatus.TIMED_OUT in statuses and not retrying:
        return WorkflowRunStatus.TIMED_OUT
    if TaskStatus.WAITING_APPROVAL in statuses:
        return WorkflowRunStatus.WAITING_APPROVAL
    if TaskStatus.WAITING_INPUT in statuses:
        return WorkflowRunStatus.WAITING_INPUT
    if statuses & {
        TaskStatus.WAITING_CALLBACK,
        TaskStatus.RUNNING,
        TaskStatus.QUEUED,
        TaskStatus.RETRY_WAIT,
    }:
        return WorkflowRunStatus.RUNNING
    if TaskStatus.REJECTED in statuses:
        return WorkflowRunStatus.FAILED
    return current_status
