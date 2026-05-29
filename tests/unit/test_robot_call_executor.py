"""Unit tests for the robot_call executor (plan 170, I1).

No DB / no network: the executor dispatches via an injectable dispatcher and
parks the task in WAITING_CALLBACK. Target resolution fails closed when no
approved endpoint can be resolved.
"""
from __future__ import annotations

import pytest

from dibaso_common.errors import AppError
from dibaso_workflows.contracts.engine import build_task_input_envelope
from dibaso_workflows.executors.robot_call import (
    RobotCallExecutor,
    RobotDispatchRequest,
    reset_robot_dispatcher,
    set_robot_dispatcher,
)


class _RecordingDispatcher:
    def __init__(self) -> None:
        self.calls: list[RobotDispatchRequest] = []

    async def dispatch(self, request, *, ctx):
        self.calls.append(request)
        return {"accepted": True, "endpoint": request.endpoint}


def _task(mapping: dict, run_input: dict, *, attempt: int = 0) -> dict:
    return {
        "task_id": "22222222-2222-2222-2222-222222222222",
        "attempt": attempt,
        "input_json": build_task_input_envelope(
            task_kind="robot_call", mapping=mapping, run_input=run_input
        ),
    }


@pytest.mark.asyncio
async def test_dispatch_resolves_from_targets_map_and_waits():
    dispatcher = _RecordingDispatcher()
    set_robot_dispatcher(dispatcher)
    try:
        executor = RobotCallExecutor()
        task = _task(
            {"target": "arm1", "action": "pick", "parameters": {"bin": "A"}},
            {"robot_targets": {"arm1": "http://arm1.local/pick"}},
        )
        result = await executor.execute(task, {}, {}, None, None)
        assert result.waiting_status == "WAITING_CALLBACK"
        assert result.output_json["endpoint"] == "http://arm1.local/pick"
        assert result.output_json["sequence_token"] == (
            "22222222-2222-2222-2222-222222222222:0"
        )
        assert len(dispatcher.calls) == 1
        assert dispatcher.calls[0].parameters == {"bin": "A"}
    finally:
        reset_robot_dispatcher()


@pytest.mark.asyncio
async def test_dispatch_resolves_from_proxy_url():
    reset_robot_dispatcher()
    executor = RobotCallExecutor()
    task = _task(
        {"target": "agv7", "action": "move"},
        {"robot_proxy_url": "http://proxy.local"},
    )
    result = await executor.execute(task, {}, {}, None, None)
    assert result.output_json["endpoint"] == "http://proxy.local/agv7/move"


@pytest.mark.asyncio
async def test_sequence_token_changes_per_attempt():
    reset_robot_dispatcher()
    executor = RobotCallExecutor()
    base_map = {"target": "agv7", "action": "move"}
    base_in = {"robot_proxy_url": "http://proxy.local"}
    r0 = await executor.execute(_task(base_map, base_in, attempt=0), {}, {}, None, None)
    r1 = await executor.execute(_task(base_map, base_in, attempt=1), {}, {}, None, None)
    assert r0.output_json["sequence_token"] != r1.output_json["sequence_token"]


@pytest.mark.asyncio
async def test_unresolved_target_fails_closed():
    reset_robot_dispatcher()
    executor = RobotCallExecutor()
    # No robot_targets map and no proxy url -> cannot resolve -> fail closed,
    # NO hardware command emitted.
    task = _task({"target": "arm1", "action": "pick"}, {})
    with pytest.raises(AppError, match="WF_ROBOT_TARGET_UNRESOLVED"):
        await executor.execute(task, {}, {}, None, None)


@pytest.mark.asyncio
async def test_missing_target_fails_closed():
    reset_robot_dispatcher()
    executor = RobotCallExecutor()
    task = _task({"action": "pick"}, {"robot_proxy_url": "http://proxy.local"})
    with pytest.raises(AppError, match="WF_ROBOT_TARGET_UNRESOLVED"):
        await executor.execute(task, {}, {}, None, None)
