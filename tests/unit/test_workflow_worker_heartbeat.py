"""The job worker heartbeats a running attempt and turns swept attempts into task events (BUG-30)."""

import asyncio
import uuid

import pytest
from job_worker import workflow_jobs

TENANT, RUN, TASK = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()


async def _noop(*_args, **_kwargs) -> None:
    return None


async def _run_once(loop, done: asyncio.Event) -> None:
    task = asyncio.create_task(loop(None))
    await asyncio.wait_for(done.wait(), 2)
    task.cancel()


@pytest.mark.asyncio
async def test_ready_task_loop_heartbeats_while_the_executor_runs(monkeypatch):
    beats: list = []
    done = asyncio.Event()
    claims = [[{"task_id": TASK, "run_id": RUN, "tenant_id": TENANT, "node_key": "n"}]]

    async def claim(*_args, **_kwargs):
        if claims:
            return claims.pop()
        done.set()
        return []

    async def attempt(*_args, **_kwargs):
        return {"attempt_id": "a1", "attempt_no": 1}

    async def beat(_pool, _ctx, attempt_id):
        beats.append(attempt_id)

    class _Slow:
        async def execute(self, **_kwargs):
            await asyncio.sleep(0.1)
            return type("R", (), {"waiting_status": None, "output_json": {}})()

    monkeypatch.setenv("DIBASO_WF_HEARTBEAT_SECONDS", "0.02")
    monkeypatch.setenv("DIBASO_WF_TASK_SECONDS", "60")
    for name, fake in {
        "claim_ready_tasks": claim,
        "start_task_attempt": attempt,
        "heartbeat_task_attempt": beat,
        "get_executor": lambda _kind: _Slow(),
        "complete_task": _noop,
        "emit_run_event": _noop,
        "_materialize_downstream": _noop,
        "_update_run_status": _noop,
    }.items():
        monkeypatch.setattr(workflow_jobs, name, fake)

    await _run_once(workflow_jobs.workflow_ready_task_loop, done)
    after_execute = len(beats)
    await asyncio.sleep(0.05)
    assert after_execute >= 2 and set(beats) == {"a1"}
    assert len(beats) == after_execute


@pytest.mark.asyncio
async def test_timeout_sweeper_loop_reports_swept_tasks(monkeypatch):
    events: list = []
    updated: list = []
    done = asyncio.Event()
    swept = {
        "task_id": TASK,
        "run_id": RUN,
        "tenant_id": TENANT,
        "node_key": "n",
        "status": "RETRY_WAIT",
    }

    async def timeout(*_args):
        return []

    async def sweep(*_args, **_kwargs):
        return [swept]

    async def emit(_pool, ctx, **kwargs):
        events.append((ctx.tenant_id, kwargs["event_type"], kwargs["to_status"]))

    async def update(_pool, _ctx, run_id, _tenant_id):
        updated.append(run_id)
        done.set()

    monkeypatch.setenv("DIBASO_WF_TIMEOUT_SECONDS", "60")
    for name, fake in {
        "timeout_tasks": timeout,
        "sweep_stuck_heartbeats": sweep,
        "emit_run_event": emit,
        "_update_run_status": update,
    }.items():
        monkeypatch.setattr(workflow_jobs, name, fake)

    await _run_once(workflow_jobs.workflow_timeout_sweeper_loop, done)
    assert events == [(TENANT, "TASK_FAILED", "RETRY_WAIT")]
    assert updated == [RUN]
