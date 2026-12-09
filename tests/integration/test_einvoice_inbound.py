"""Inbound e-invoice receipt (plan 198 E1a): archive once, KoSIT validation, supplier match by VAT ID, review, and an archive the app role cannot change."""

import dataclasses
import json
import uuid
from pathlib import Path

import asyncpg
import pytest
from dibaso_common.errors import AppError
from dibaso_common.security.security_context import SecurityContext
from dibaso_einvoice import inbound
from dibaso_workflows.control import approve_task, reject_task
from dibaso_workflows.executors.system_step import register_system_step
from dibaso_workflows.scheduler import claim_ready_tasks
from job_worker.workflow_jobs import _WORKER_CTX, _run_task

pytestmark = pytest.mark.integration

XML = (
    Path(__file__).parents[1] / "fixtures" / "einvoice" / "handmade" / "rechnung_380_skonto.xml"
).read_bytes()


@pytest.fixture
async def ctx(migrated_pool, validator_url, monkeypatch):
    monkeypatch.setenv("DIBASO_KOSIT_VALIDATOR_URL", validator_url)
    ctx = SecurityContext(
        subject="clerk",
        tenant_id=uuid.uuid4(),
        principal_id=uuid.uuid4(),
        principal_type="USER",
        roles=frozenset({"accounts_payable"}),
        claims={},
    )
    await migrated_pool.execute(
        "INSERT INTO platform.tenant (tenant_id, tenant_group_id, name) VALUES ($1, $2, 'T')",
        ctx.tenant_id,
        uuid.uuid4(),
    )
    for purpose, handler in inbound.STEPS.items():
        register_system_step(purpose, handler, platform_only=True)
    inbound.set_pool(migrated_pool)
    return ctx


async def _supplier(pool, ctx, vat: str) -> str:
    party_id = uuid.uuid4()
    await pool.execute(
        "INSERT INTO mdm.party (tenant_id, party_id, party_type) VALUES ($1, $2, 'ORGANIZATION')",
        ctx.tenant_id,
        party_id,
    )
    await pool.execute(
        "INSERT INTO mdm.organization (tenant_id, party_id, legal_name, legal_name_key, vat_number)"
        " VALUES ($1, $2, 'Lieferant GmbH', 'LIEFERANT', $3)",
        ctx.tenant_id,
        party_id,
        vat,
    )
    return str(party_id)


async def _process(pool, ctx, xml: bytes, decide=None) -> tuple[str, list[dict]]:
    received = await inbound.receive(pool, ctx, xml)
    while claimed := await claim_ready_tasks(pool, _WORKER_CTX, limit=1):
        await _run_task(pool, claimed[0], 30)
    if decide:
        task_id = await pool.fetchval(
            "SELECT task_id FROM workflow.biz_task_instance"
            " WHERE run_id = $1 AND status = 'WAITING_APPROVAL'",
            uuid.UUID(received["run_id"]),
        )
        reviewer = dataclasses.replace(ctx, subject="reviewer", principal_id=uuid.uuid4())
        await decide(pool, reviewer, task_id, reason="checked")
        while claimed := await claim_ready_tasks(pool, _WORKER_CTX, limit=1):
            await _run_task(pool, claimed[0], 30)
    status = await pool.fetchval(
        "SELECT status FROM workflow.biz_workflow_run WHERE run_id = $1",
        uuid.UUID(received["run_id"]),
    )
    document = await inbound.get_document(uuid.UUID(received["document_id"]), ctx)
    return status, document["events"]


async def test_valid_invoice_of_known_supplier_is_accepted_once(migrated_pool, ctx):
    party_id = await _supplier(migrated_pool, ctx, "de 123 456 789")
    status, events = await _process(migrated_pool, ctx, XML)
    assert status == "COMPLETED"
    assert [e["kind"] for e in events] == ["validated", "accepted"]
    assert events[0]["data"]["accepted"] is True
    assert events[1]["data"]["supplier_party_id"] == party_id
    assert events[1]["recorded_by"] == "system"
    again = await inbound.receive(migrated_pool, ctx, XML)
    assert again["duplicate"] is True
    assert await migrated_pool.fetchval("SELECT count(*) FROM workflow.biz_workflow_run") == 1


async def test_unknown_supplier_is_reviewed_and_approval_accepts(migrated_pool, ctx):
    status, events = await _process(migrated_pool, ctx, XML, approve_task)
    assert status == "COMPLETED"
    assert [e["kind"] for e in events] == ["validated", "accepted"]
    assert events[1]["data"] == {"supplier_party_id": None, "reason": "checked"}
    assert events[1]["recorded_by"] != "system"


async def test_invalid_invoice_is_reviewed_and_rejection_is_recorded(migrated_pool, ctx):
    await _supplier(migrated_pool, ctx, "DE123456789")
    xml = XML.replace(b"<cbc:BuyerReference>4711-EINKAUF</cbc:BuyerReference>", b"")
    status, events = await _process(migrated_pool, ctx, xml, reject_task)
    assert status == "FAILED"
    assert [e["kind"] for e in events] == ["validated", "rejected"]
    assert events[0]["data"]["accepted"] is False
    assert "BR-DE-15" in {m["code"] for m in events[0]["data"]["messages"]}


async def test_unreadable_file_is_refused_and_not_archived(migrated_pool, ctx):
    with pytest.raises(AppError) as refused:
        await inbound.receive(migrated_pool, ctx, b"<order/>")
    assert refused.value.code == "EINVOICE_NOT_RECOGNISED"
    assert await migrated_pool.fetchval("SELECT count(*) FROM einvoice.document") == 0


async def test_app_role_cannot_change_the_archive(migrated_pool, ctx):
    await inbound.receive(migrated_pool, ctx, XML)
    async with migrated_pool.acquire() as conn:
        await conn.execute("SET ROLE dibaso_app")
        try:
            for statement in (
                "UPDATE einvoice.document SET received_by = 'x'",
                "DELETE FROM einvoice.document",
                "UPDATE einvoice.event SET data = '{}'",
            ):
                with pytest.raises(asyncpg.InsufficientPrivilegeError):
                    await conn.execute(statement)
        finally:
            await conn.execute("RESET ROLE")
    assert (
        json.loads(await migrated_pool.fetchval("SELECT decoded::text FROM einvoice.document"))[
            "invoice"
        ]["invoice_number"]
        == "VR26-000123"
    )
