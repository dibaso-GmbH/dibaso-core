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

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

import celpy
import celpy.celtypes
from dibaso_common.errors import AppError

from dibaso_workflows.clock import FixedJitter, JitterSource
from dibaso_workflows.compiler import CompiledWorkflow
from dibaso_workflows.contracts.dsl import GatewayNode, RetryPolicy, TaskNode
from dibaso_workflows.contracts.statuses import TaskStatus, WorkflowRunStatus


def compute_next_tasks(
    task_statuses: dict[str, TaskStatus],
    compiled: CompiledWorkflow,
) -> list[str]:
    """Given current task statuses, determine which node_keys are ready to execute.

    A node is ready if all its predecessors (in reverse_adjacency) are COMPLETED
    or APPROVED, and the node itself has not been started yet.

    NOTE: This is the *gateway-naive* helper retained for backward compatibility
    and for the replayer's determinism check on linear graphs. Branch-aware
    scheduling uses :func:`compute_ready_tasks`, which resolves gateways via
    recorded gateway decisions.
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


# Statuses that let the DAG continue past a task node. COMPLETED/APPROVED are
# successful completions. REJECTED is a *terminal business decision*, not a
# crash: an approval gate that rejects still produces a decision output and the
# DAG must route onward (typically to a quarantine/compensation branch via a
# gateway). The unsuccessful nature of a rejection is captured at run-status
# level (``transition_run_status`` → FAILED), not by halting propagation.
# Genuine failures (FAILED/TIMED_OUT) are intentionally NOT here.
_SATISFIED_STATUSES: tuple[TaskStatus, ...] = (
    TaskStatus.COMPLETED,
    TaskStatus.APPROVED,
    TaskStatus.REJECTED,
)


def forward_reached(
    task_statuses: dict[str, TaskStatus],
    compiled: CompiledWorkflow,
    gateway_decisions: dict[str, str],
) -> set[str]:
    """Set of node_keys reachable along *live* paths from the start node.

    A path crosses a task node only when that task is COMPLETED/APPROVED, and
    crosses a gateway only along the branch recorded in ``gateway_decisions``.
    Pure function — no DB, no clock, no random.

    Iterates to a fixpoint rather than relying on a single topological pass:
    loop back-edges make the topological order invalid for forward propagation
    (a loop gateway can appear *before* its body), so one pass could miss the
    loop's exit branch.
    """
    nodes = compiled.nodes
    reached: set[str] = {compiled.start_node_key}
    changed = True
    while changed:
        changed = False
        for node_key in compiled.topological_order:
            if node_key not in reached:
                continue
            node = nodes[node_key]
            if isinstance(node, GatewayNode):
                chosen = gateway_decisions.get(node_key)
                if chosen is not None and chosen not in reached:
                    reached.add(chosen)
                    changed = True
            else:
                if task_statuses.get(node_key) in _SATISFIED_STATUSES:
                    for succ in compiled.adjacency.get(node_key, []):
                        if succ not in reached:
                            reached.add(succ)
                            changed = True
    return reached


def compute_ready_tasks(
    task_statuses: dict[str, TaskStatus],
    compiled: CompiledWorkflow,
    gateway_decisions: dict[str, str] | None = None,
) -> list[str]:
    """Gateway-aware readiness: the node_keys of TaskNodes ready to materialize.

    A gateway is considered *resolved* once a decision for it exists in
    ``gateway_decisions`` (recorded as a GATEWAY_DECISION event by the
    scheduler). Only the chosen branch of a resolved gateway is live; dead
    branches impose no join constraint. Task→task joins keep AND semantics:
    a task is ready only when every live task-predecessor is satisfied.

    Gateways/timers/subworkflows are never returned — they are not materialized
    as ``biz_task_instance`` rows.
    """
    gateway_decisions = gateway_decisions or {}
    nodes = compiled.nodes
    reverse = compiled.reverse_adjacency
    reached = forward_reached(task_statuses, compiled, gateway_decisions)

    ready: list[str] = []
    for node_key in compiled.topological_order:
        node = nodes[node_key]
        if not isinstance(node, TaskNode):
            continue
        if node_key in task_statuses:
            continue
        if node_key not in reached:
            continue

        predecessors = reverse.get(node_key, [])
        if not predecessors:
            # The start node (no predecessors) is ready when reached.
            ready.append(node_key)
            continue

        ok = True
        has_live_edge = False
        for pred in predecessors:
            pred_node = nodes[pred]
            if isinstance(pred_node, GatewayNode):
                if gateway_decisions.get(pred) == node_key:
                    has_live_edge = True
                # gateway that chose a different branch: dead edge, ignore
            else:
                if pred in reached:
                    has_live_edge = True
                    if task_statuses.get(pred) not in _SATISFIED_STATUSES:
                        ok = False
        if has_live_edge and ok:
            ready.append(node_key)
    return ready


def select_gateway_branch(
    gateway: GatewayNode,
    outgoing_edges: list,
    context_json: dict[str, Any],
) -> str | None:
    """Choose the live outgoing branch of an ``if``/``switch`` gateway.

    Evaluates each outgoing edge's ``condition_cel`` against ``context_json``
    and returns the first edge whose condition is truthy. An edge with no
    ``condition_cel`` is treated as the fallback/default branch. Loop gateways
    are handled by the loop scheduler (see I2) and return ``None`` here.

    Pure function — NEVER uses eval(); only cel-python.
    """
    if gateway.gateway_type in ("if", "switch"):
        fallback: str | None = None
        for edge in outgoing_edges:
            cel = getattr(edge, "condition_cel", None)
            if cel is None:
                fallback = edge.to_node
                continue
            if _truthy(_evaluate_cel(cel, context_json)):
                return edge.to_node
        return fallback
    return None


def _can_reach(compiled: CompiledWorkflow, start: str, target: str) -> bool:
    """Pure DFS: can ``target`` be reached from ``start`` along adjacency edges?"""
    seen: set[str] = set()
    stack = [start]
    while stack:
        node = stack.pop()
        if node == target:
            return True
        if node in seen:
            continue
        seen.add(node)
        stack.extend(compiled.adjacency.get(node, []))
    return False


def loop_continue_exit_targets(
    compiled: CompiledWorkflow, gateway_key: str
) -> tuple[str | None, str | None]:
    """Resolve a loop gateway's (continue_target, exit_target).

    The *continue* edge leads to a node that can reach the gateway again (the
    loop body); the *exit* edge leads to a node that cannot. Pure function.
    """
    out_targets = compiled.adjacency.get(gateway_key, [])
    continue_target: str | None = None
    exit_target: str | None = None
    for to_node in out_targets:
        if _can_reach(compiled, to_node, gateway_key):
            continue_target = to_node
        else:
            exit_target = to_node
    return continue_target, exit_target


def loop_body_task_nodes(compiled: CompiledWorkflow, gateway_key: str) -> list[str]:
    """Task node_keys that form a loop body (on a cycle through the gateway).

    A node is in the body if it is reachable from the continue target AND can
    itself reach the gateway. Gateways/timers are excluded (only TaskNodes are
    materialized). Returned in topological order for determinism. Pure.
    """
    continue_target, _ = loop_continue_exit_targets(compiled, gateway_key)
    if continue_target is None:
        return []
    body: list[str] = []
    for node_key in compiled.topological_order:
        node = compiled.nodes[node_key]
        if not isinstance(node, TaskNode):
            continue
        if _can_reach(compiled, continue_target, node_key) and _can_reach(
            compiled, node_key, gateway_key
        ):
            body.append(node_key)
    return body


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
            raise AppError(
                "WF_GATEWAY_MISSING_FIELD",
                meta={"node_key": gateway.node_key, "gw_type": "if", "field": "condition_cel"},
            )
        result = _evaluate_cel(gateway.condition_cel, context_json)
        return str(result) if result else None

    elif gateway.gateway_type == "switch":
        if not gateway.cases:
            raise AppError(
                "WF_GATEWAY_MISSING_FIELD",
                meta={"node_key": gateway.node_key, "gw_type": "switch", "field": "cases"},
            )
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
            raise AppError(
                "WF_GATEWAY_MISSING_FIELD",
                meta={
                    "node_key": gateway.node_key,
                    "gw_type": "loop",
                    "field": "loop_condition_cel",
                },
            )
        result = _evaluate_cel(gateway.loop_condition_cel, context_json)
        return "continue" if result else "exit"

    return None


def _cel_sum(items: Any) -> Any:
    """CEL extension: numeric ``sum()`` over a list (CEL lacks reduce).

    Enables loop-accumulation expressions such as
    ``sum(robot_pick.accumulated.map(o, o.picked_qty)) >= inputs.required_qty``
    (plan 170, I2). Pure and deterministic. An empty list sums to 0; a
    non-numeric element yields a CEL error (caught upstream).
    """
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
    """Evaluate a CEL expression against a context dict. Never uses eval().

    The context is converted to native CEL types (bool/int/float/string/list/
    map/null) via :func:`celpy.json_to_cel` so that gateway expressions such as
    ``amount > 1000``, ``hermetic_preview.passed == true``, and
    ``static_admission.verdict == 'ALLOW'`` evaluate correctly instead of being
    coerced to strings. Nested node outputs (e.g. ``verify_artifact.verified``)
    are addressable because each value retains its JSON type.

    A numeric ``sum()`` extension is registered for loop-accumulation
    expressions (plan 170, I2); standard CEL has no reduce.
    """
    env = celpy.Environment()
    ast = env.compile(expression)
    prog = env.program(ast, functions={"sum": _cel_sum})
    activation = {k: celpy.json_to_cel(v) for k, v in context.items()}
    try:
        result = prog.evaluate(activation)
    except celpy.CELEvalError as exc:
        raise AppError(
            "WF_CEL_EVALUATION_FAILED",
            meta={"expression": expression, "detail": str(exc)},
        ) from exc
    if isinstance(result, celpy.CELEvalError):
        raise AppError(
            "WF_CEL_EVALUATION_FAILED",
            meta={"expression": expression, "detail": str(result)},
        )
    return result


def _truthy(value: Any) -> bool:
    """Coerce a CEL evaluation result to a Python bool without surprises."""
    if isinstance(value, celpy.CELEvalError):
        return False
    return bool(value)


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
        retry_policy.initial_interval_seconds
        * (retry_policy.backoff_coefficient ** (attempt_no - 1)),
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
    # A task awaiting an asynchronous external callback (e.g. robot_call) does
    # not block a worker; the run is still actively in-flight.
    if TaskStatus.WAITING_CALLBACK in statuses:
        return WorkflowRunStatus.RUNNING

    # If any running or queued → run is running
    if statuses & {TaskStatus.RUNNING, TaskStatus.QUEUED, TaskStatus.RETRY_WAIT}:
        return WorkflowRunStatus.RUNNING

    # No active, no waiting, not all-success: a REJECTED approval gate makes the
    # run unsuccessful. This is only reached once any downstream quarantine /
    # compensation branch has itself reached a terminal state.
    if TaskStatus.REJECTED in statuses:
        return WorkflowRunStatus.FAILED

    return current_status
