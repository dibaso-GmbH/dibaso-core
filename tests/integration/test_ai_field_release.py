"""ai-field-release (plan 199 C2): a tenant admin other than the requester releases a column toward external models until a day; nobody else can."""

import dataclasses
import uuid
from datetime import date, timedelta

import pytest
from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.security.clearance import RELEASES, active_releases
from dibaso_common.security.security_context import SecurityContext
from dibaso_common.tenant_settings import write_tenant_setting
from dibaso_composition.ai_release import apply_release, request_release
from dibaso_workflows.control import approve_task, reject_task
from dibaso_workflows.executors.system_step import register_system_step
from dibaso_workflows.scheduler import claim_ready_tasks
from job_worker.workflow_jobs import _WORKER_CTX, _run_task

pytestmark = pytest.mark.integration
COLUMN = "mdm.person.last_name"
LABELS = {
    COLUMN: ("PERSONAL", "NONE"),
    "mdm.party.party_id": ("INTERNAL", "NONE"),
    "mdm.bank_account.iban_normalized": ("FINANCIAL_SENSITIVE", "HIDE"),
    "hr.salary.amount": ("HR_SENSITIVE", "NONE"),
}
UNTIL = date.today() + timedelta(days=30)


@pytest.fixture
async def requester(migrated_pool) -> SecurityContext:
    ctx = SecurityContext(
        subject="clerk",
        tenant_id=uuid.uuid4(),
        principal_id=uuid.uuid4(),
        principal_type="HUMAN",
        roles=frozenset({"tenant_user", "tenant_admin"}),
        claims={},
    )
    await migrated_pool.execute(
        "INSERT INTO platform.tenant (tenant_id, tenant_group_id, name) VALUES ($1, $2, 'T')",
        ctx.tenant_id,
        uuid.uuid4(),
    )
    register_system_step("ai.release_field", apply_release, platform_only=True)
    return ctx


async def _decide(pool, requester, decide, approver_roles: set[str]) -> None:
    run = await request_release(pool, requester, LABELS, column=COLUMN, until=UNTIL, reason="demo")
    while claimed := await claim_ready_tasks(pool, _WORKER_CTX, limit=1):
        await _run_task(pool, claimed[0], 30)
    task_id = await pool.fetchval(
        "SELECT task_id FROM workflow.biz_task_instance"
        " WHERE run_id = $1 AND status = 'WAITING_APPROVAL'",
        uuid.UUID(run["run_id"]),
    )
    approver = dataclasses.replace(
        requester, subject="admin", principal_id=uuid.uuid4(), roles=frozenset(approver_roles)
    )
    await decide(pool, approver, task_id, reason="ok")
    while claimed := await claim_ready_tasks(pool, _WORKER_CTX, limit=1):
        await _run_task(pool, claimed[0], 30)


async def test_an_approved_release_opens_the_column_until_its_day(migrated_pool, requester):
    await _decide(migrated_pool, requester, approve_task, {"tenant_admin"})
    assert await active_releases(migrated_pool, requester) == {COLUMN}
    async with rls_connection(migrated_pool, requester) as conn:
        await write_tenant_setting(
            conn, requester, RELEASES, {COLUMN: (date.today() - timedelta(days=1)).isoformat()}
        )
    assert await active_releases(migrated_pool, requester) == set()


async def test_a_rejected_request_changes_nothing(migrated_pool, requester):
    await _decide(migrated_pool, requester, reject_task, {"tenant_admin"})
    assert await active_releases(migrated_pool, requester) == set()


@pytest.mark.parametrize(
    ("roles", "same_person", "code"),
    [
        ({"tenant_user"}, False, "WF_APPROVAL_ROLE_REQUIRED"),
        ({"tenant_admin"}, True, "WF_APPROVAL_SELF_APPROVAL_FORBIDDEN"),
    ],
)
async def test_only_another_tenant_admin_approves(
    migrated_pool, requester, roles, same_person, code
):
    async def approve(pool, approver, task_id, reason):
        await approve_task(pool, requester if same_person else approver, task_id, reason=reason)

    with pytest.raises(AppError) as refused:
        await _decide(migrated_pool, requester, approve, roles)
    assert refused.value.code == code
    assert await active_releases(migrated_pool, requester) == set()


@pytest.mark.parametrize(
    ("column", "days"),
    [
        ("mdm.party.party_id", 30),
        ("mdm.bank_account.iban_normalized", 30),
        ("hr.salary.amount", 30),
        ("mdm.person.shoe_size", 30),
        (COLUMN, 91),
        (COLUMN, -1),
    ],
)
async def test_a_release_that_cannot_open_the_column_is_refused(column, days):
    with pytest.raises(AppError) as refused:
        await request_release(
            None,
            None,
            LABELS,
            column=column,
            until=date.today() + timedelta(days=days),
            reason="demo",
        )
    assert refused.value.code == "AI_RELEASE_NOT_POSSIBLE"
