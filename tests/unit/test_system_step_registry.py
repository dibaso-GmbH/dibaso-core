"""A1 unit tests — pluggable system_step handler registry."""

from __future__ import annotations

import pytest
from dibaso_common.errors import AppError
from dibaso_workflows.contracts.engine import build_task_input_envelope
from dibaso_workflows.executors.system_step import (
    SystemStepExecutor,
    clear_system_steps,
    register_system_step,
    registered_purposes,
)


@pytest.fixture(autouse=True)
def _isolate_registry():
    clear_system_steps()
    yield
    clear_system_steps()


def _task(purpose: str | None, *, run_input=None, upstream=None):
    mapping = {"purpose": purpose} if purpose is not None else {}
    return {
        "node_key": "step",
        "input_json": build_task_input_envelope(
            task_kind="system_step",
            mapping=mapping,
            run_input=run_input or {},
            upstream=upstream or {},
        ),
    }


@pytest.mark.asyncio
async def test_dispatch_by_purpose_returns_handler_dict():
    async def handler(*, task_input, pool, ctx):
        return {"verdict": "ALLOW", "echo": task_input["run_input"]}

    register_system_step("extension.static_admission", handler)
    assert registered_purposes() == ["extension.static_admission"]

    result = await SystemStepExecutor().execute(
        _task("extension.static_admission", run_input={"capsule": "x"}),
        {},
        {},
        None,
        None,
    )
    assert result.output_json == {"verdict": "ALLOW", "echo": {"capsule": "x"}}
    assert result.waiting_status is None


@pytest.mark.asyncio
async def test_unknown_purpose_raises():
    register_system_step("known", lambda *, task_input, pool, ctx: _async({}))
    with pytest.raises(AppError, match="WF_SYSTEM_STEP_PURPOSE_UNKNOWN"):
        await SystemStepExecutor().execute(_task("nope"), {}, {}, None, None)


@pytest.mark.asyncio
async def test_missing_purpose_raises():
    with pytest.raises(AppError, match="WF_SYSTEM_STEP_PURPOSE_MISSING"):
        await SystemStepExecutor().execute(_task(None), {}, {}, None, None)


@pytest.mark.asyncio
async def test_handler_receives_canonical_envelope_root_and_downstream():
    seen = {}

    async def handler(*, task_input, pool, ctx):
        seen.update(task_input)
        return {"ok": True}

    register_system_step("p", handler)
    # downstream task (has upstream) and root task (no upstream) both work
    await SystemStepExecutor().execute(
        _task("p", run_input={"a": 1}, upstream={"prev": {"v": 2}}), {}, {}, None, None
    )
    assert set(seen.keys()) == {"task_kind", "mapping", "run_input", "upstream"}
    assert seen["upstream"]["prev"]["v"] == 2


@pytest.mark.asyncio
async def test_handler_may_request_waiting_status():
    async def handler(*, task_input, pool, ctx):
        return {"waiting_status": "WAITING_CALLBACK", "ticket": "abc"}

    register_system_step("p", handler)
    result = await SystemStepExecutor().execute(_task("p"), {}, {}, None, None)
    assert result.waiting_status == "WAITING_CALLBACK"
    assert result.output_json == {"ticket": "abc"}


@pytest.mark.asyncio
async def test_clear_system_steps_isolates():
    register_system_step("p", lambda *, task_input, pool, ctx: _async({}))
    clear_system_steps()
    assert registered_purposes() == []


async def _async(value):
    return value


async def test_platform_only_purpose_refuses_non_platform_runs() -> None:
    register_system_step("p", lambda *, task_input, pool, ctx: _async({}), platform_only=True)
    task = _task("p") | {"source_kind": "CORE"}
    with pytest.raises(AppError) as exc:
        await SystemStepExecutor().execute(task=task, run={}, context={}, pool=None, ctx=None)
    assert exc.value.code == "WF_SYSTEM_STEP_PLATFORM_ONLY"
    task["source_kind"] = "PLATFORM"
    result = await SystemStepExecutor().execute(task=task, run={}, context={}, pool=None, ctx=None)
    assert result.output_json == {}
