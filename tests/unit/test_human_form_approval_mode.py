"""A2 unit tests — human_form approval vs input mode selection."""

from __future__ import annotations

import pytest
from dibaso_workflows.contracts.engine import build_task_input_envelope
from dibaso_workflows.contracts.statuses import TaskStatus
from dibaso_workflows.executors.human_form import HumanFormExecutor


def _task(mode: str | None):
    mapping = {"mode": mode} if mode is not None else {}
    return {
        "node_key": "approve",
        "input_json": build_task_input_envelope(task_kind="human_form", mapping=mapping),
    }


@pytest.mark.asyncio
async def test_approval_mode_waits_for_approval():
    result = await HumanFormExecutor().execute(_task("approval"), {}, {}, None, None)
    assert result.waiting_status == TaskStatus.WAITING_APPROVAL.value


@pytest.mark.asyncio
async def test_default_mode_waits_for_input():
    result = await HumanFormExecutor().execute(_task(None), {}, {}, None, None)
    assert result.waiting_status == TaskStatus.WAITING_INPUT.value


@pytest.mark.asyncio
async def test_explicit_input_mode_waits_for_input():
    result = await HumanFormExecutor().execute(_task("input"), {}, {}, None, None)
    assert result.waiting_status == TaskStatus.WAITING_INPUT.value


def _auto_approve_task(auto_approve: bool, source_kind: str) -> dict:
    return {
        "node_key": "approve",
        "source_kind": source_kind,
        "input_json": build_task_input_envelope(
            task_kind="human_form",
            mapping={"mode": "approval"},
            run_input={"auto_approve": auto_approve},
        ),
    }


@pytest.mark.asyncio
async def test_auto_approve_completes_with_system_decision_in_platform_runs():
    result = await HumanFormExecutor().execute(
        _auto_approve_task(True, "PLATFORM"), {}, {}, None, None
    )
    assert result.waiting_status is None
    assert result.output_json == {"decision": "approved", "decided_by": "SYSTEM", "auto": True}


@pytest.mark.asyncio
@pytest.mark.parametrize(("auto_approve", "source_kind"), [(False, "PLATFORM"), (True, "CORE")])
async def test_auto_approve_waits_unless_platform(auto_approve, source_kind):
    task = _auto_approve_task(auto_approve, source_kind)
    result = await HumanFormExecutor().execute(task, {}, {}, None, None)
    assert result.waiting_status == TaskStatus.WAITING_APPROVAL.value
