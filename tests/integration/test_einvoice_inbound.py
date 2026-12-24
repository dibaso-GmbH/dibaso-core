"""Inbound e-invoice receipt (plans 198 E1a, 200): archive once, KoSIT validation, supplier match, the supplier review, the self-approval setting, an archive the app role cannot change, and the measure of cases with and without a person (plan 213 G0)."""

import dataclasses
import json
import sys
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

import asyncpg
import pytest
from core_api.workflow_api import retry_task
from dibaso_common.errors import AppError
from dibaso_common.security.security_context import SecurityContext
from dibaso_common.tenant_settings import write_tenant_setting
from dibaso_einvoice import inbound
from dibaso_party.organizations import create_organization
from dibaso_workflows.control import submit_task
from dibaso_workflows.executors.system_step import register_system_step
from dibaso_workflows.measure import measure_cases
from dibaso_workflows.scheduler import claim_ready_tasks
from job_worker.workflow_jobs import _WORKER_CTX, _run_task

from scripts.measure_cases import main

pytestmark = pytest.mark.integration

XML = (
    Path(__file__).parents[1] / "fixtures" / "einvoice" / "handmade" / "rechnung_380_skonto.xml"
).read_bytes()
INVALID = XML.replace(b"<cbc:BuyerReference>4711-EINKAUF</cbc:BuyerReference>", b"")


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


STUTTGART = {"street_line": "Musterstraße 1", "postcode": "70173", "city": "Stuttgart"}


async def _supplier(pool, ctx, name: str, vat_id: str | None = None, **address) -> str:
    async with pool.acquire() as conn:
        return await create_organization(
            conn,
            ctx.tenant_id,
            name=name,
            vat_id=vat_id,
            country="DE",
            role_code="SUPPLIER",
            **{**STUTTGART, **address},
        )


async def _work(pool) -> None:
    while claimed := await claim_ready_tasks(pool, _WORKER_CTX, limit=1):
        await _run_task(pool, claimed[0], 30)


async def _process(pool, ctx, xml: bytes, review=None, reviewer=None) -> tuple[str, list[dict]]:
    received = await inbound.receive(pool, ctx, xml)
    run_id = uuid.UUID(received["run_id"])
    await _work(pool)
    if review:
        task_id = await pool.fetchval(
            "SELECT task_id FROM workflow.biz_task_instance"
            " WHERE run_id = $1 AND status = 'WAITING_INPUT'",
            run_id,
        )
        reviewer = reviewer or dataclasses.replace(
            ctx, subject="reviewer", principal_id=uuid.uuid4()
        )
        await submit_task(pool, reviewer, task_id, review)
        await _work(pool)
    status = await pool.fetchval(
        "SELECT status FROM workflow.biz_workflow_run WHERE run_id = $1", run_id
    )
    document = await inbound.get_document(uuid.UUID(received["document_id"]), ctx)
    return status, document["events"]


async def test_valid_invoice_of_known_supplier_is_accepted_once(migrated_pool, ctx):
    party_id = await _supplier(migrated_pool, ctx, "Anders AG", "de 123 456 789")
    status, events = await _process(migrated_pool, ctx, XML)
    assert status == "COMPLETED"
    assert [e["kind"] for e in events] == ["validated", "accepted"]
    assert events[0]["data"]["accepted"] is True
    assert events[1]["data"]["supplier_party_id"] == party_id
    assert events[1]["recorded_by"] == "system"
    again = await inbound.receive(migrated_pool, ctx, XML)
    assert again["duplicate"] is True
    assert await migrated_pool.fetchval("SELECT count(*) FROM workflow.biz_workflow_run") == 1


async def test_spelling_variant_without_vat_id_matches_at_the_same_address(migrated_pool, ctx):
    party_id = await _supplier(migrated_pool, ctx, "Beispiel-Maschinenbau GmbH & Co. KG")
    status, events = await _process(migrated_pool, ctx, XML)
    assert (status, events[1]["data"]["supplier_party_id"]) == ("COMPLETED", party_id)


async def test_near_match_is_reviewed_and_the_reviewer_picks_it(migrated_pool, ctx):
    party_id = await _supplier(
        migrated_pool, ctx, "Beispiel Maschinenbau GmbH", postcode="80331", city="München"
    )
    choice = {"decision": "accept", "supplier_party_id": party_id, "reason": "moved"}
    status, events = await _process(migrated_pool, ctx, XML, choice)
    assert status == "COMPLETED"
    assert events[1]["kind"] == "accepted"
    assert events[1]["data"] == {"supplier_party_id": party_id, "reason": "moved"}
    assert events[1]["recorded_by"] != str(ctx.principal_id)


async def test_new_supplier_is_created_from_the_seller(migrated_pool, ctx):
    choice = {"decision": "accept", "supplier_party_id": "new", "reason": "first invoice"}
    status, events = await _process(migrated_pool, ctx, XML, choice)
    created = events[1]["data"]["supplier_party_id"]
    assert status == "COMPLETED"
    assert await migrated_pool.fetchrow(
        "SELECT legal_name, vat_number FROM mdm.organization WHERE party_id = $1",
        uuid.UUID(created),
    ) == ("Beispiel Maschinenbau GmbH", "DE123456789")


async def test_invalid_invoice_is_reviewed_and_rejection_is_recorded(migrated_pool, ctx):
    await _supplier(migrated_pool, ctx, "Anders AG", "DE123456789")
    choice = {"decision": "reject", "supplier_party_id": None, "reason": "BR-DE-15"}
    status, events = await _process(migrated_pool, ctx, INVALID, choice)
    assert status == "COMPLETED"
    assert [e["kind"] for e in events] == ["validated", "rejected"]
    assert events[0]["data"]["accepted"] is False
    assert "BR-DE-15" in {m["code"] for m in events[0]["data"]["messages"]}


async def test_uploader_may_decide_only_when_the_tenant_allows_it(migrated_pool, ctx):
    choice = {"decision": "accept", "supplier_party_id": "new", "reason": "own upload"}
    with pytest.raises(AppError) as refused:
        await _process(migrated_pool, ctx, XML, choice, reviewer=ctx)
    assert refused.value.code == "WF_APPROVAL_SELF_APPROVAL_FORBIDDEN"
    async with migrated_pool.acquire() as conn:
        await write_tenant_setting(conn, ctx, inbound.SELF_APPROVAL, True)
    xml = XML.replace(b"VR26-000123", b"VR26-000124")
    status, events = await _process(migrated_pool, ctx, xml, choice, reviewer=ctx)
    assert (status, events[1]["recorded_by"]) == ("COMPLETED", str(ctx.principal_id))
    assert (
        await migrated_pool.fetchval(
            "SELECT payload->>'new' FROM audit.event_log WHERE event_type = 'TENANT_SETTING_CHANGED'"
        )
        == "true"
    )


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


async def test_measure_counts_the_cases_with_and_without_a_person(
    migrated_pool, pg_env, ctx, monkeypatch, capsys, validator_url
):
    since = datetime.now(UTC)
    await _supplier(migrated_pool, ctx, "Anders AG", "DE123456789")
    clean = await _process(migrated_pool, ctx, XML)
    reviewer = dataclasses.replace(ctx, subject="reviewer", principal_id=uuid.uuid4())
    choice = {"decision": "reject", "supplier_party_id": None, "reason": "BR-DE-15"}
    reviewed = await _process(migrated_pool, ctx, INVALID, choice, reviewer)
    other = dataclasses.replace(ctx, tenant_id=uuid.uuid4())
    await migrated_pool.execute(
        "INSERT INTO platform.tenant (tenant_id, tenant_group_id, name) VALUES ($1, $2, 'O')",
        other.tenant_id,
        uuid.uuid4(),
    )
    assert (await _process(migrated_pool, other, XML))[0] == "WAITING_INPUT"
    monkeypatch.setenv("DIBASO_KOSIT_VALIDATOR_URL", "http://127.0.0.1:9")
    failed = await _process(migrated_pool, ctx, XML.replace(b"VR26-000123", b"VR26-000124"))
    assert [clean[0], reviewed[0], failed[0]] == ["COMPLETED", "COMPLETED", "FAILED"]
    assert (clean[1][1]["recorded_by"], reviewed[1][1]["recorded_by"]) == (
        "system",
        str(reviewer.principal_id),
    )

    until = datetime.now(UTC)
    measure = await measure_cases(migrated_pool, ctx, inbound.SLUG, since, until)
    assert (
        measure.started,
        measure.complete_without_person,
        measure.complete_with_person,
        measure.manual_act,
        measure.closed_not_complete,
        measure.open,
        measure.approved_by_system,
    ) == (3, 1, 1, 0, 1, 0, 0)
    [task] = measure.human_tasks
    assert (task.node_key, task.gateway) == ("review", "clean_gate")
    assert task.reason == ("validate.accepted == true",)
    assert task.wait_seconds >= 0
    day = since.date()
    days = ["--since", str(day - timedelta(days=1)), "--until", str(day + timedelta(days=2))]
    monkeypatch.setattr(
        sys, "argv", ["m", "--tenant", str(ctx.tenant_id), "--slug", inbound.SLUG, *days]
    )
    monkeypatch.setenv("DATABASE_URL", pg_env.dsn)
    await main()
    printed = capsys.readouterr().out.splitlines()
    assert printed[:7] == [
        "started: 3",
        "complete_without_person: 1",
        "complete_with_person: 1",
        "manual_act: 0",
        "closed_not_complete: 1",
        "open: 0",
        "approved_by_system: 0",
    ]
    assert printed[7].startswith(
        "human_task: node=review gateway=clean_gate reason=validate.accepted == true tasks=1 "
    )
    assert len(printed) == 8

    monkeypatch.setenv("DIBASO_KOSIT_VALIDATOR_URL", validator_url)
    task_id = await migrated_pool.fetchval(
        "SELECT task_id FROM workflow.biz_task_instance WHERE status = 'FAILED'"
    )
    await retry_task(task_id, None, ctx, migrated_pool)
    await _work(migrated_pool)
    again = await measure_cases(migrated_pool, ctx, inbound.SLUG, since, datetime.now(UTC))
    assert (
        again.complete_without_person,
        again.complete_with_person,
        again.manual_act,
        again.closed_not_complete,
    ) == (1, 2, 1, 0)
    assert again.human_tasks == measure.human_tasks
