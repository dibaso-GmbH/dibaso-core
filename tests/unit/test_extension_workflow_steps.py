"""C1 unit tests — composition system-step handlers.

The deterministic admission gate runs for real (binary-free Python mirror).
Artifact verification is stubbed (cosign/syft may be absent). Event-ledger
writes are exercised with ``pool=None`` (no-op) — DB persistence is covered by
the integration suite.
"""

from __future__ import annotations

import uuid

import dibaso_composition.workflow_steps as ws
import pytest
from dibaso_common.errors import AppError
from dibaso_common.security.security_context import SecurityContext
from dibaso_composition.artifact.contract import VerificationResult
from dibaso_workflows.contracts.engine import build_task_input_envelope
from dibaso_workflows.executors.system_step import (
    SystemStepExecutor,
    clear_system_steps,
    registered_purposes,
)

_CTX = SecurityContext(
    subject="worker",
    tenant_id=uuid.uuid4(),
    principal_id=None,
    principal_type="SERVICE",
    roles=frozenset(),
    claims={},
)


def _task(purpose: str, run_input: dict):
    return {
        "node_key": purpose,
        "input_json": build_task_input_envelope(
            task_kind="system_step",
            mapping={"purpose": purpose},
            run_input=run_input,
        ),
    }


@pytest.fixture(autouse=True)
def _isolate_registry():
    clear_system_steps()
    yield
    clear_system_steps()


def test_register_handlers_registers_all_purposes():
    ws.register_handlers()
    purposes = set(registered_purposes())
    assert {
        "extension.static_admission",
        "extension.hermetic_preview",
        "extension.verify_artifact",
        "extension.stage",
        "extension.promote",
        "extension.quarantine",
    } <= purposes


@pytest.mark.asyncio
async def test_static_admission_allows_clean_extension():
    facts = {
        "extension_id": "demo",
        "version": "1.0.0",
        "tests": {"count": 3, "e2e_count": 2},
    }
    out = await ws.static_admission(
        task_input={"run_input": {"admission_facts": facts}}, pool=None, ctx=None
    )
    assert out["verdict"] == "ALLOW"
    assert out["denies"] == []


@pytest.mark.asyncio
async def test_static_admission_denies_destructive_migration():
    facts = {
        "extension_id": "bad",
        "version": "1.0.0",
        "tests": {"count": 3, "e2e_count": 2},
        "sql": {"has_destructive": True, "framework_object_mutations": ["platform.tenant"]},
    }
    out = await ws.static_admission(
        task_input={"run_input": {"admission_facts": facts}}, pool=None, ctx=None
    )
    assert out["verdict"] == "DENY"
    codes = {d["code"] for d in out["denies"]}
    assert codes  # at least one deny reason recorded


@pytest.mark.asyncio
async def test_verify_artifact_pass(monkeypatch):
    monkeypatch.setattr(ws, "verify_capsule", lambda *a, **k: VerificationResult(ok=True))
    descriptor = {
        "extension_id": "demo",
        "version": "1.0.0",
        "digest": "sha256:abc",
        "tar_path": "/tmp/demo.tar",
        "provenance": {
            "builder_id": "github",
            "source_ref": "git+x",
            "artifact_digest": "sha256:abc",
        },
    }
    out = await ws.verify_artifact(
        task_input={"run_input": {"capsule": descriptor, "production": True}},
        pool=None,
        ctx=None,
    )
    assert out["verified"] is True
    assert out["reasons"] == []
    assert out["capsule_digest"] == "sha256:abc"
    assert out["builder_id"] == "github"


@pytest.mark.asyncio
async def test_verify_artifact_fail(monkeypatch):
    monkeypatch.setattr(
        ws,
        "verify_capsule",
        lambda *a, **k: VerificationResult(ok=False, failures=["digest mismatch"]),
    )
    out = await ws.verify_artifact(
        task_input={
            "run_input": {
                "capsule": {"digest": "sha256:zzz", "tar_path": "/tmp/x.tar"},
                "production": True,
            }
        },
        pool=None,
        ctx=None,
    )
    assert out["verified"] is False
    assert "digest mismatch" in out["reasons"]


@pytest.mark.asyncio
async def test_verify_artifact_unpackaged_dev_passes_with_warning(monkeypatch):
    monkeypatch.setenv("DIBASO_EXTENSION_DEV_MODE", "1")
    descriptor = {
        "extension_id": "demo",
        "version": "1.0.0",
        "digest": "sha256:abc",
        "provenance": {"builder_id": "dibaso-composition", "source_ref": "bundle:x"},
    }
    out = await ws.verify_artifact(
        task_input={"run_input": {"capsule": descriptor, "production": False}},
        pool=None,
        ctx=None,
    )
    assert out["verified"] is True
    assert out["warnings"] == ["unpackaged_dev_activation"]
    assert out["builder_id"] == "dibaso-composition"


@pytest.mark.asyncio
async def test_hermetic_preview_pass_and_fail():
    ok = await ws.hermetic_preview(
        task_input={"run_input": {"preview": {"passed": True, "evidence_ref": "ev-1"}}},
        pool=None,
        ctx=None,
    )
    assert ok == {"passed": True, "evidence_ref": "ev-1", "outcome": "PASS"}

    bad = await ws.hermetic_preview(
        task_input={"run_input": {"preview": {"passed": False}}}, pool=None, ctx=None
    )
    assert bad["passed"] is False
    assert bad["outcome"] == "FAIL"


@pytest.mark.asyncio
async def test_stage_promote_quarantine_states():
    s = await ws.stage(task_input={"run_input": {}}, pool=None, ctx=None)
    assert s == {"state": "STAGED"}
    p = await ws.promote(task_input={"run_input": {}}, pool=None, ctx=None)
    assert p["state"] == "ACTIVE"
    assert p["execution"] is None
    q = await ws.quarantine(
        task_input={"run_input": {"quarantine_state": "DENIED", "quarantine_reason": "deny"}},
        pool=None,
        ctx=None,
    )
    assert q == {"state": "DENIED"}


class _Conn:
    def __init__(self, row=None):
        self.row = row

    async def fetchrow(self, *_args):
        return self.row

    async def execute(self, *_args):
        return None

    def transaction(self):
        return _Ctx(self)


class _Ctx:
    def __init__(self, value):
        self.value = value

    async def __aenter__(self):
        return self.value

    async def __aexit__(self, *_exc):
        return False


class _Pool:
    def __init__(self, conn: _Conn):
        self.conn = conn

    def acquire(self):
        return _Ctx(self.conn)


@pytest.mark.asyncio
async def test_promote_unknown_activation_is_not_found():
    with pytest.raises(AppError) as exc:
        await ws.promote(
            task_input={"run_input": {"activation_id": "00000000-0000-0000-0000-000000000001"}},
            pool=_Pool(_Conn()),
            ctx=_CTX,
        )
    assert exc.value.code == "EXT_ACTIVATION_NOT_FOUND"


@pytest.mark.asyncio
async def test_handler_dispatch_through_executor():
    ws.register_handlers()
    facts = {
        "extension_id": "demo",
        "version": "1.0.0",
        "tests": {"count": 3, "e2e_count": 2},
    }
    result = await SystemStepExecutor().execute(
        _task("extension.static_admission", {"admission_facts": facts})
        | {"source_kind": "PLATFORM"},
        {},
        {},
        None,
        None,
    )
    assert result.output_json["verdict"] == "ALLOW"


@pytest.mark.asyncio
async def test_static_admission_applies_production_capsule_and_approvals():
    facts = {
        "extension_id": "demo",
        "version": "1.0.0",
        "tests": {"count": 3, "e2e_count": 2},
        "sql": {"has_destructive": True},
        "approvals": {"destructive_migration": True},
    }
    dev = await ws.static_admission(
        task_input={"run_input": {"admission_facts": facts}}, pool=None, ctx=None
    )
    assert dev["verdict"] == "ALLOW"
    prod = await ws.static_admission(
        task_input={"run_input": {"admission_facts": facts, "production": True, "capsule": {}}},
        pool=None,
        ctx=None,
    )
    assert {d["code"] for d in prod["denies"]} == {"EXT_PROVENANCE_REQUIRED", "EXT_SBOM_REQUIRED"}


@pytest.mark.asyncio
async def test_verify_artifact_unpackaged_without_dev_mode_is_rejected(monkeypatch):
    monkeypatch.delenv("DIBASO_EXTENSION_DEV_MODE", raising=False)
    out = await ws.verify_artifact(
        task_input={"run_input": {"capsule": {"digest": "sha256:abc"}, "production": False}},
        pool=None,
        ctx=None,
    )
    assert out["verified"] is False


_ACTIVATION = "00000000-0000-0000-0000-000000000002"


def _row(status: str) -> dict:
    return {"status": status, "snapshot_id": _ACTIVATION, "bundle_id": "b", "bundle_version": "1"}


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "handler,status", [("stage", "PENDING_REVIEW"), ("promote", "IN_APPROVAL")]
)
async def test_stage_and_promote_check_the_stored_status(handler, status):
    with pytest.raises(AppError) as exc:
        await getattr(ws, handler)(
            task_input={"run_input": {"activation_id": _ACTIVATION}},
            pool=_Pool(_Conn(_row(status))),
            ctx=_CTX,
        )
    assert exc.value.code == "EXT_INVALID_LIFECYCLE_TRANSITION"


@pytest.mark.asyncio
async def test_promote_executes_the_plan_migrations(monkeypatch):
    plan = type(
        "Plan", (), {"migration_sql": {"ext/sql/0001.sql": "CREATE TABLE mdm.x (id int);"}}
    )()
    seen = {}

    async def _execute(conn, plan_, activation, **kwargs):
        seen.update(kwargs)
        return {"status": "ACTIVE"}

    monkeypatch.setattr(ws, "build_plan", lambda *_a: plan)
    monkeypatch.setattr(ws, "execute_activation", _execute)
    out = await ws.promote(
        task_input={"run_input": {"activation_id": _ACTIVATION}},
        pool=_Pool(_Conn(_row("STAGED"))),
        ctx=_CTX,
    )
    assert out["state"] == "ACTIVE"
    assert seen == {"sql_loader": plan.migration_sql}


@pytest.mark.asyncio
async def test_execute_activation_without_a_suite_runner_reports_tests_not_run():
    from dibaso_composition.activator import execute_activation
    from dibaso_composition.models import ActivationPlan, EffectiveSnapshot

    plan = ActivationPlan(
        plan_id=_ACTIVATION,
        bundle_id="b",
        bundle_version="1",
        selected_extensions=[],
        selected_extension_refs=[],
        resolved_order=[],
        hard_conflicts=[],
        soft_collisions=[],
        migration_plan={"items": []},
        test_plan={},
        snapshot=EffectiveSnapshot([], [], [], {}, "h"),
        requires_hitl=False,
        auto_promote_eligible=True,
    )
    out = await execute_activation(
        _Conn(), plan, {"activation_id": _ACTIVATION, "snapshot_id": _ACTIVATION}
    )
    assert out["status"] == "ACTIVE"
    assert out["tests_passed"] is None
