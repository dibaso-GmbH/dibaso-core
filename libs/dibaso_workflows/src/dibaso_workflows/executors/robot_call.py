"""Robot call executor (plan 170, I1).

Dispatches a physical/hardware goal asynchronously (WMS / ROS 2 Action style)
and parks the task in ``WAITING_CALLBACK`` without consuming a worker thread.
The robot proxy later resumes the task via the signed callback endpoint
``POST /v1/workflow-tasks/{task_id}/callback`` (see ``core_api.workflow_api``).

This module lives in the executor layer (NOT the deterministic zone), so
network IO is permitted here. The dispatcher is injectable so unit/contract
tests run with no real robot proxy.

Dispatch safety: the robot target/action must resolve to exactly one approved
endpoint. An ambiguous or unresolved target FAILS CLOSED with
``WF_ROBOT_TARGET_UNRESOLVED`` before any hardware command is emitted.
"""

from __future__ import annotations
from dibaso_common.observability import log_call

import json
import os
from dataclasses import dataclass
from typing import Any, Protocol

from dibaso_common.errors import AppError
from dibaso_common.security.security_context import SecurityContext

from dibaso_workflows.executors.base import ExecutorResult, TaskExecutor
from dibaso_workflows.contracts.statuses import TaskStatus


@dataclass(frozen=True, slots=True)
class RobotDispatchRequest:
    """A resolved, single-target hardware goal ready to dispatch."""

    target: str
    action: str
    endpoint: str
    parameters: dict[str, Any]
    sequence_token: str
    callback_url: str | None = None


class RobotDispatcher(Protocol):
    """Transport that delivers a resolved goal to a robot proxy."""

    async def dispatch(
        self, request: RobotDispatchRequest, *, ctx: SecurityContext
    ) -> dict[str, Any]:
        """Deliver the goal and return an acknowledgement payload.

        Raises ``AppError('WF_ROBOT_DISPATCH_FAILED')`` if the proxy is
        unreachable after the transport's own retries.
        """
        ...


class _NullRobotDispatcher:
    """Default dispatcher used until a real robot proxy is provisioned.

    It performs NO network IO and simply acknowledges the goal. Real
    deployments register an HTTP/ROS dispatcher via ``set_robot_dispatcher``.
    """

    async def dispatch(
        self, request: RobotDispatchRequest, *, ctx: SecurityContext
    ) -> dict[str, Any]:
        return {
            "accepted": True,
            "transport": "null",
            "endpoint": request.endpoint,
            "sequence_token": request.sequence_token,
        }


_dispatcher: RobotDispatcher = _NullRobotDispatcher()


def set_robot_dispatcher(dispatcher: RobotDispatcher) -> None:
    """Install the active robot dispatcher (real proxy transport or a fake)."""
    global _dispatcher
    _dispatcher = dispatcher


def reset_robot_dispatcher() -> None:
    """Restore the no-op default dispatcher (used by tests for isolation)."""
    global _dispatcher
    _dispatcher = _NullRobotDispatcher()


def get_robot_dispatcher() -> RobotDispatcher:
    return _dispatcher


def _resolve_endpoint(target: str, action: str, run_input: dict[str, Any]) -> str:
    """Resolve a (target, action) to EXACTLY ONE approved endpoint.

    Resolution sources, in order:
      1. ``run_input['robot_targets']`` — a tenant-config map {target: endpoint}.
      2. ``DIBASO_ROBOT_PROXY_URL`` env (single shared proxy) combined with the
         target/action as a path.

    Fails closed (``WF_ROBOT_TARGET_UNRESOLVED``) if the target is missing,
    empty, or maps to anything other than a single endpoint.
    """
    if not target or not action:
        raise AppError(
            "WF_ROBOT_TARGET_UNRESOLVED",
            meta={"target": target or "", "action": action or ""},
        )

    targets = run_input.get("robot_targets")
    if isinstance(targets, dict):
        matches = [
            endpoint
            for key, endpoint in targets.items()
            if key == target and isinstance(endpoint, str) and endpoint
        ]
        if len(matches) == 1:
            return matches[0]
        if len(matches) > 1:
            raise AppError(
                "WF_ROBOT_TARGET_UNRESOLVED",
                meta={"target": target, "reason": "ambiguous"},
            )

    proxy = run_input.get("robot_proxy_url") or os.environ.get("DIBASO_ROBOT_PROXY_URL")
    if isinstance(proxy, str) and proxy:
        return f"{proxy.rstrip('/')}/{target}/{action}"

    raise AppError(
        "WF_ROBOT_TARGET_UNRESOLVED",
        meta={"target": target, "reason": "no_endpoint"},
    )


class RobotCallExecutor(TaskExecutor):
    """Dispatches a hardware goal and waits for an external callback."""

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
        run_input = envelope.get("run_input") or {}
        mapping = envelope.get("mapping") or {}

        target = str(mapping.get("target") or run_input.get("robot_target") or "")
        action = str(mapping.get("action") or run_input.get("robot_action") or "")
        parameters = mapping.get("parameters") or run_input.get("robot_parameters") or {}
        if not isinstance(parameters, dict):
            parameters = {}

        endpoint = _resolve_endpoint(target, action, run_input)

        # Sequence token is stable per task attempt: it guards the callback
        # against out-of-order / stale resumes (a replayed or duplicate goal
        # carries the same token; a superseded attempt carries a different one).
        attempt = task.get("attempt", 0)
        sequence_token = f"{task.get('task_id')}:{attempt}"

        dispatch_request = RobotDispatchRequest(
            target=target,
            action=action,
            endpoint=endpoint,
            parameters=parameters,
            sequence_token=sequence_token,
            callback_url=run_input.get("callback_url"),
        )

        ack = await get_robot_dispatcher().dispatch(dispatch_request, ctx=ctx)

        return ExecutorResult(
            output_json={
                "status": "DISPATCHED",
                "target": target,
                "action": action,
                "endpoint": endpoint,
                "sequence_token": sequence_token,
                "ack": ack,
            },
            waiting_status=TaskStatus.WAITING_CALLBACK.value,
        )
