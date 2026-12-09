"""AI street-alias proposals for unresolved locations and the steward review that stores them (plan 192 P6)."""

from __future__ import annotations

import json
import re
import uuid

import pytest
from dibaso_address import importer, sources
from dibaso_ai_runtime import AIChatResponse
from dibaso_common.db.rls import rls_connection
from dibaso_common.security.security_context import SecurityContext
from dibaso_examples import master_data
from dibaso_workflows.control import approve_task, reject_task
from dibaso_workflows.executors import ai_step
from dibaso_workflows.executors.system_step import register_system_step
from dibaso_workflows.scheduler import claim_ready_tasks
from job_worker.workflow_jobs import _WORKER_CTX, _run_task

pytestmark = pytest.mark.integration

GENEVA = "CH:101456133"
RHONE = "10115978"


class _FakeService:
    def __init__(self) -> None:
        self.answer: dict | None = None
        self.requests: list = []

    async def chat(self, request):
        self.requests.append(request)
        first = re.search(r'"ref_street_id": "(\w+)"', request.messages[-1].content)[1]
        answer = self.answer or {"ref_street_id": first, "reason": "The only street there."}
        return AIChatResponse(provider_alias="fake", model_alias="fake", content=json.dumps(answer))


@pytest.fixture
def service(monkeypatch):
    fake = _FakeService()
    monkeypatch.setattr(ai_step, "build_default_runtime_service", lambda **_: fake)
    monkeypatch.setenv("DIBASO_ADDRESS_ALIAS_PROPOSALS_PER_CYCLE", "5")
    return fake


@pytest.fixture
async def ctx(migrated_pool):
    ctx = SecurityContext(
        subject="steward",
        tenant_id=uuid.uuid4(),
        principal_id=uuid.uuid4(),
        principal_type="USER",
        roles=frozenset({"master_data_steward"}),
        claims={},
    )
    await migrated_pool.execute(
        "INSERT INTO platform.tenant (tenant_id, tenant_group_id, name) VALUES ($1, $2, 'T')",
        ctx.tenant_id,
        uuid.uuid4(),
    )
    for purpose in ("check_street_alias_proposal", "apply_street_alias"):
        register_system_step(purpose, getattr(master_data, purpose), platform_only=True)
    return ctx


async def _contact(pool, ctx, last_name: str, street_line: str, postal_code: str = "1204") -> str:
    async with rls_connection(pool, ctx) as conn:
        result = await master_data.create_or_merge_contact(
            conn,
            tenant_id=ctx.tenant_id,
            first_name="Anna",
            last_name=last_name,
            street_line=street_line,
            postal_code=postal_code,
            city="Ginevra",
            country_code="CH",
        )
    return result.location_id


async def _load(pool, tmp_path) -> None:
    async with pool.acquire() as conn:
        await importer.load(conn, "CH", await sources.fetch("CH", "sample", tmp_path))


async def _proposals(pool, ctx) -> list[dict]:
    rows = await pool.fetch(
        "SELECT run_id, status, input_json FROM workflow.biz_workflow_run"
        " WHERE tenant_id = $1 AND slug = 'street-alias-review' ORDER BY started_at",
        ctx.tenant_id,
    )
    return [{**r, "input": json.loads(r["input_json"])} for r in rows]


async def _work(pool) -> None:
    while claimed := await claim_ready_tasks(pool, _WORKER_CTX, limit=1):
        await _run_task(pool, claimed[0], 30)


async def _run_status(pool, run_id) -> str:
    return await pool.fetchval(
        "SELECT status FROM workflow.biz_workflow_run WHERE run_id = $1", run_id
    )


async def _decide(pool, ctx, run_id, decide) -> str:
    await _work(pool)
    task_id = await pool.fetchval(
        "SELECT task_id FROM workflow.biz_task_instance"
        " WHERE run_id = $1 AND node_key = 'review' AND status = 'WAITING_APPROVAL'",
        run_id,
    )
    await decide(pool, ctx, task_id)
    await _work(pool)
    return await _run_status(pool, run_id)


async def _aliases(pool, ctx) -> list[tuple]:
    rows = await pool.fetch(
        "SELECT alias_key, ref_street_id FROM mdm.street_alias WHERE tenant_id = $1", ctx.tenant_id
    )
    return [tuple(r) for r in rows]


async def _ref(pool, location_id: str) -> str | None:
    return await pool.fetchval(
        "SELECT address_ref FROM mdm.location WHERE location_id = $1::uuid", location_id
    )


async def test_proposals_are_off_by_default(migrated_pool, ctx, service, monkeypatch, tmp_path):
    monkeypatch.delenv("DIBASO_ADDRESS_ALIAS_PROPOSALS_PER_CYCLE")
    await _load(migrated_pool, tmp_path)
    await _contact(migrated_pool, ctx, "Rossi", "Via del Rodano 14")

    await master_data.backfill_address_refs(migrated_pool)
    assert await _proposals(migrated_pool, ctx) == []


async def test_approved_proposal_resolves_on_next_backfill(migrated_pool, ctx, service, tmp_path):
    pool = migrated_pool
    await _load(pool, tmp_path)
    location = await _contact(pool, ctx, "Rossi", "Via del Rodano 14")
    assert await _ref(pool, location) is None

    await master_data.backfill_address_refs(pool)
    [proposal] = await _proposals(pool, ctx)
    assert proposal["input"]["alias_key"] == "STREET:RODANO"
    assert proposal["input"]["candidates"] == [{"ref_street_id": RHONE, "name": "Rue du Rhône"}]

    assert await _decide(pool, ctx, proposal["run_id"], approve_task) == "COMPLETED"
    [request] = service.requests
    assert "VIA DEL RODANO 14, 1204 GINEVRA (CH)" in request.messages[-1].content
    assert '"name": "Rue du Rhône"' in request.messages[-1].content
    assert request.temperature == 0.0
    assert await _aliases(pool, ctx) == [("STREET:RODANO", RHONE)]

    await master_data.backfill_address_refs(pool)
    assert await _ref(pool, location) == GENEVA
    assert len(await _proposals(pool, ctx)) == 1


async def test_proposal_outside_the_candidates_opens_no_review(
    migrated_pool, ctx, service, tmp_path
):
    pool = migrated_pool
    service.answer = {"ref_street_id": "10006621", "reason": "Bahnhofstrasse in Zürich."}
    await _load(pool, tmp_path)
    await _contact(pool, ctx, "Rossi", "Via del Rodano 14")

    await master_data.backfill_address_refs(pool)
    [proposal] = await _proposals(pool, ctx)
    await _work(pool)
    assert await _run_status(pool, proposal["run_id"]) == "COMPLETED"
    nodes = await pool.fetch(
        "SELECT node_key FROM workflow.biz_task_instance WHERE run_id = $1", proposal["run_id"]
    )
    assert {r["node_key"] for r in nodes} == {"propose", "check"}
    assert await _aliases(pool, ctx) == []


async def test_rejected_proposal_changes_nothing(migrated_pool, ctx, service, tmp_path):
    pool = migrated_pool
    await _load(pool, tmp_path)
    location = await _contact(pool, ctx, "Rossi", "Via del Rodano 14")

    await master_data.backfill_address_refs(pool)
    [proposal] = await _proposals(pool, ctx)
    assert await _decide(pool, ctx, proposal["run_id"], reject_task) == "FAILED"
    assert await _aliases(pool, ctx) == []
    await master_data.backfill_address_refs(pool)
    assert await _ref(pool, location) is None
    assert len(await _proposals(pool, ctx)) == 1


async def test_cap_per_cycle_and_one_run_per_alias_per_load(
    migrated_pool, ctx, service, monkeypatch, tmp_path
):
    pool = migrated_pool
    monkeypatch.setenv("DIBASO_ADDRESS_ALIAS_PROPOSALS_PER_CYCLE", "1")
    await _load(pool, tmp_path)
    for name, street_line in (
        ("Rossi", "Via del Rodano 14"),
        ("Keller", "Rodanostrasse 15"),
        ("Favre", "Rottenstrasse 1"),
    ):
        await _contact(pool, ctx, name, street_line)

    counts = []
    for _ in range(3):
        await master_data.backfill_address_refs(pool)
        counts.append(len(await _proposals(pool, ctx)))
    assert counts == [1, 2, 2]
    assert {p["input"]["alias_key"] for p in await _proposals(pool, ctx)} == {
        "STREET:RODANO",
        "STREET:ROTTEN",
    }

    await _load(pool, tmp_path)
    await master_data.backfill_address_refs(pool)
    assert len(await _proposals(pool, ctx)) == 3


async def test_postcode_with_too_many_candidates_is_skipped(
    migrated_pool, ctx, service, monkeypatch, tmp_path
):
    monkeypatch.setattr(master_data, "_MAX_ALIAS_CANDIDATES", 0)
    await _load(migrated_pool, tmp_path)
    await _contact(migrated_pool, ctx, "Rossi", "Via del Rodano 14")

    await master_data.backfill_address_refs(migrated_pool)
    assert await _proposals(migrated_pool, ctx) == []


async def test_one_alias_key_maps_to_a_street_per_postcode(migrated_pool, ctx, service, tmp_path):
    pool = migrated_pool
    await _load(pool, tmp_path)
    rhone = await _contact(pool, ctx, "Rossi", "Via del Rodano 14")
    lausanne = await _contact(pool, ctx, "Bianchi", "Via del Rodano 15", "1201")

    await master_data.backfill_address_refs(pool)
    proposals = await _proposals(pool, ctx)
    assert sorted(p["input"]["postcode"] for p in proposals) == ["1201", "1204"]
    for proposal in proposals:
        assert await _decide(pool, ctx, proposal["run_id"], approve_task) == "COMPLETED"
    assert sorted(await _aliases(pool, ctx)) == [
        ("STREET:RODANO", "10106513"),
        ("STREET:RODANO", RHONE),
    ]

    await master_data.backfill_address_refs(pool)
    assert (await _ref(pool, rhone), await _ref(pool, lausanne)) == (GENEVA, "CH:101485303")
