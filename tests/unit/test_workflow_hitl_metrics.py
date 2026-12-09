"""HITL metrics: an approval gate counts a request; approve and reject observe the time since the task was created."""

import uuid
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta

import pytest
from dibaso_common.security.security_context import SecurityContext
from dibaso_workflows import control
from dibaso_workflows.contracts.engine import build_task_input_envelope
from dibaso_workflows.executors.human_form import HumanFormExecutor
from prometheus_client import REGISTRY


def _sample(name: str, **labels: str) -> float:
    labels = {"service": "dibaso-workflows", "kind": "workflow_task", **labels}
    return REGISTRY.get_sample_value(name, labels) or 0.0


@pytest.mark.asyncio
async def test_approval_gate_counts_a_hitl_request():
    before = _sample("dibaso_hitl_requests_total", status="WAITING_APPROVAL")
    task = {
        "input_json": build_task_input_envelope(
            task_kind="human_form", mapping={"mode": "approval"}
        )
    }
    await HumanFormExecutor().execute(task, {}, {}, None, None)
    assert _sample("dibaso_hitl_requests_total", status="WAITING_APPROVAL") == before + 1


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("action", "decision"), [("approve_task", "approved"), ("reject_task", "rejected")]
)
async def test_decision_observes_time_since_task_creation(action, decision, monkeypatch):
    row = {
        "run_id": uuid.uuid4(),
        "tenant_id": uuid.uuid4(),
        "node_key": "approve",
        "collab_thread_id": None,
        "created_at": datetime.now(UTC) - timedelta(seconds=60),
        "input_json": None,
        "created_by": "author",
    }

    class _Conn:
        async def fetchrow(self, *_):
            return row

    @asynccontextmanager
    async def _rls(*_):
        yield _Conn()

    async def _noop(*_, **__):
        return None

    monkeypatch.setattr(control, "rls_connection", _rls)
    monkeypatch.setattr(control, "emit_run_event", _noop)
    monkeypatch.setattr(control, "resume_run", _noop)
    ctx = SecurityContext(
        subject="reviewer",
        tenant_id=row["tenant_id"],
        principal_id=None,
        principal_type="USER",
        roles=frozenset(),
        claims={},
    )
    count, total = (f"dibaso_hitl_decision_duration_seconds_{s}" for s in ("count", "sum"))
    before_count, before_sum = _sample(count, decision=decision), _sample(total, decision=decision)

    out = await getattr(control, action)(None, ctx, uuid.uuid4())

    assert out["status"] == decision.upper()
    assert _sample(count, decision=decision) == before_count + 1
    assert _sample(total, decision=decision) - before_sum >= 60
