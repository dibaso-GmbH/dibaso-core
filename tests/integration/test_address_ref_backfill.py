"""Address-ref backfill after a reference load and the steward review it opens (plan 192 P5)."""

from __future__ import annotations

import json
import uuid

import pytest
from dibaso_address import importer, sources
from dibaso_common.db.rls import rls_connection
from dibaso_common.security.security_context import SecurityContext
from dibaso_examples.master_data import (
    apply_address_ref_review,
    backfill_address_refs,
    create_or_merge_contact,
)
from dibaso_workflows.control import approve_task, reject_task
from dibaso_workflows.executors.system_step import register_system_step
from dibaso_workflows.scheduler import claim_ready_tasks
from job_worker.workflow_jobs import _WORKER_CTX, _run_task

pytestmark = pytest.mark.integration

GENEVA = "CH:101456133"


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
    register_system_step("apply_address_ref_review", apply_address_ref_review, platform_only=True)
    return ctx


async def _contact(pool, ctx, last_name: str, street_line: str, city: str) -> str:
    async with rls_connection(pool, ctx) as conn:
        result = await create_or_merge_contact(
            conn,
            tenant_id=ctx.tenant_id,
            first_name="Anna",
            last_name=last_name,
            street_line=street_line,
            postal_code="1204",
            city=city,
            country_code="CH",
        )
    return result.location_id


async def _load(pool, tmp_path, drop: str | None = None) -> None:
    source = await sources.fetch("CH", "sample", tmp_path)
    if drop:
        partial = tmp_path / "partial.csv"
        lines = source.path.read_text(encoding="utf-8").splitlines()
        partial.write_text("\n".join(x for x in lines if drop not in x), encoding="utf-8")
        source = await sources.fetch("CH", str(partial), tmp_path)
    async with pool.acquire() as conn:
        await importer.load(conn, "CH", source)


async def _refs(pool, ctx) -> dict[str, str | None]:
    rows = await pool.fetch(
        "SELECT location_id::text, address_ref FROM mdm.location WHERE tenant_id = $1",
        ctx.tenant_id,
    )
    return {r["location_id"]: r["address_ref"] for r in rows}


async def _reviews(pool, ctx) -> list[dict]:
    rows = await pool.fetch(
        "SELECT run_id, status, input_json FROM workflow.biz_workflow_run"
        " WHERE tenant_id = $1 AND slug = 'address-ref-review' ORDER BY started_at",
        ctx.tenant_id,
    )
    return [{**r, "input": json.loads(r["input_json"])} for r in rows]


async def _work(pool) -> None:
    while claimed := await claim_ready_tasks(pool, _WORKER_CTX, limit=1):
        await _run_task(pool, claimed[0], 30)


async def _decide(pool, ctx, run_id, decide) -> str:
    await _work(pool)
    task_id = await pool.fetchval(
        "SELECT task_id FROM workflow.biz_task_instance"
        " WHERE run_id = $1 AND status = 'WAITING_APPROVAL'",
        run_id,
    )
    await decide(pool, ctx, task_id)
    await _work(pool)
    return await pool.fetchval(
        "SELECT status FROM workflow.biz_workflow_run WHERE run_id = $1", run_id
    )


async def test_clash_opens_one_merge_review_and_approval_merges(migrated_pool, ctx, tmp_path):
    pool = migrated_pool
    first = await _contact(pool, ctx, "Keller", "Rhonestrasse 14", "Genf")
    second = await _contact(pool, ctx, "Favre", "Rue du Rhône 14", "Genève")
    assert first != second
    await _load(pool, tmp_path)

    await backfill_address_refs(pool)
    refs = await _refs(pool, ctx)
    holder = next(loc for loc, ref in refs.items() if ref == GENEVA)
    duplicate = next(loc for loc, ref in refs.items() if ref is None)
    [review] = await _reviews(pool, ctx)
    assert review["input"]["action"] == "merge"
    assert review["input"]["address_ref"] == GENEVA
    assert review["input"]["location"]["location_id"] == duplicate
    assert review["input"]["survivor"]["location_id"] == holder

    await _load(pool, tmp_path)
    await backfill_address_refs(pool)
    assert len(await _reviews(pool, ctx)) == 1

    assert await _decide(pool, ctx, review["run_id"], approve_task) == "COMPLETED"
    assert await _refs(pool, ctx) == {holder: GENEVA}
    links = await pool.fetch(
        "SELECT location_id::text FROM mdm.party_location WHERE tenant_id = $1", ctx.tenant_id
    )
    assert [r["location_id"] for r in links] == [holder, holder]


async def test_retired_ref_opens_clear_review_and_rejection_changes_nothing(
    migrated_pool, ctx, tmp_path
):
    pool = migrated_pool
    await _load(pool, tmp_path)
    location = await _contact(pool, ctx, "Keller", "Rhonestrasse 14", "Genf")
    assert await _refs(pool, ctx) == {location: GENEVA}

    await _load(pool, tmp_path, drop=GENEVA.removeprefix("CH:"))
    await backfill_address_refs(pool)
    [review] = await _reviews(pool, ctx)
    assert review["input"]["action"] == "clear"
    assert review["input"]["address_ref"] is None
    assert review["input"]["location"]["address_ref"] == GENEVA

    assert await _decide(pool, ctx, review["run_id"], reject_task) == "FAILED"
    assert await _refs(pool, ctx) == {location: GENEVA}


async def test_approved_clear_review_drops_the_retired_ref(migrated_pool, ctx, tmp_path):
    pool = migrated_pool
    await _load(pool, tmp_path)
    location = await _contact(pool, ctx, "Keller", "Rhonestrasse 14", "Genf")
    await _load(pool, tmp_path, drop=GENEVA.removeprefix("CH:"))
    await backfill_address_refs(pool)
    [review] = await _reviews(pool, ctx)

    assert await _decide(pool, ctx, review["run_id"], approve_task) == "COMPLETED"
    assert await _refs(pool, ctx) == {location: None}
