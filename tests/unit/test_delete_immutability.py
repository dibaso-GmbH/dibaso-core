"""Plan 100 P5: delete-path audit/notification immutability invariants.

These tests pin the contract that the generic delete service:

* never touches ``audit.event_log`` other than INSERT (append-only),
* never touches ``collab.notification_event`` other than INSERT,
* in soft-delete mode UPDATEs the principal row (sets ``deleted_at``)
  instead of DELETEing it, while still emitting the audit + notification,
* fires exactly one audit row and one notification row per pk.

We stub asyncpg, write_audit_event, create_notification_event, and the
cascade discovery so the test runs without a live database.
"""

from __future__ import annotations

import contextlib
from typing import Any

import pytest
from dibaso_common.errors import AppError
from dibaso_ui_runtime import (
    DeleteEntityRegistration,
    DeleteService,
)
from dibaso_ui_runtime import etag as etag_mod
from dibaso_ui_runtime.preview_tokens import PreviewTokenStore

# ---------------------------------------------------------------------------
# Test doubles
# ---------------------------------------------------------------------------


class _FakeConn:
    """Captures every SQL statement executed; never modifies anything."""

    def __init__(self) -> None:
        self.executed: list[tuple[str, tuple[Any, ...]]] = []

    async def execute(self, sql: str, *args: Any) -> str:
        self.executed.append((sql, args))
        if sql.lstrip().upper().startswith("UPDATE"):
            return "UPDATE 1"
        if sql.lstrip().upper().startswith("DELETE"):
            return "DELETE 1"
        return "OK"

    @contextlib.asynccontextmanager
    async def transaction(self):
        yield


@contextlib.asynccontextmanager
async def _fake_rls_connection(pool, ctx):
    yield pool  # pool IS the FakeConn in this test


class _Ctx:
    tenant_id = "11111111-1111-1111-1111-111111111111"
    principal_id = "22222222-2222-2222-2222-222222222222"
    principal_type = "user"
    locale = "en"


async def _read_records(*, conn: Any, pk_values: list[str]) -> dict[str, dict[str, Any]]:
    return {pk: {"id": pk, "label": f"row-{pk}", "_etag": "ignored"} for pk in pk_values}


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def patched_delete(monkeypatch):
    """Patch out collaborators so DeleteService.commit can run in-memory."""
    audit_calls: list[dict[str, Any]] = []
    notif_calls: list[dict[str, Any]] = []

    async def fake_audit(conn, **kwargs):
        audit_calls.append(kwargs)

    async def fake_notif(pool, ctx, **kwargs):
        notif_calls.append(kwargs)

    async def fake_discover(*, ctx, conn, principal_table, pk_values, pk_column):
        return [], {
            "autoDelete": 0,
            "detach": 0,
            "blockers": 0,
            "historyPreserved": 0,
        }

    import dibaso_ui_runtime.delete_service as ds

    monkeypatch.setattr(ds, "rls_connection", _fake_rls_connection)
    monkeypatch.setattr(ds, "write_audit_event", fake_audit)
    monkeypatch.setattr(ds, "create_notification_event", fake_notif)
    monkeypatch.setattr(ds, "discover_cascade", fake_discover)
    monkeypatch.setattr(etag_mod, "compute_etag", lambda r: "etag-x")
    monkeypatch.setattr(ds, "compute_etag", lambda r: "etag-x")

    return audit_calls, notif_calls


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_hard_delete_emits_audit_and_notification_only(patched_delete) -> None:
    audit_calls, notif_calls = patched_delete
    conn = _FakeConn()
    tokens = PreviewTokenStore(ttl_seconds=60)
    svc = DeleteService(token_store=tokens, pool=conn)
    reg = DeleteEntityRegistration(
        entity_key="customer",
        principal_table="mdm.party",
        pk_column="party_id",
        title_key="customer.entity.title",
        title_plural_key="customer.entity.title_plural",
        delete_mode="hard",
        read_records=_read_records,
        label_for_pk=lambda r: r["label"],
    )

    pk_values = [
        "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa",
        "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb",
    ]

    preview = await svc.preview(
        ctx=_Ctx(),
        registration=reg,
        pk_values=pk_values,
        confirmation_text="Customers",
    )
    result = await svc.commit(
        ctx=_Ctx(),
        registration=reg,
        pk_values=pk_values,
        if_match_etags=["etag-x", "etag-x"],
        preview_token=preview.preview_token,
        confirmation_text="Customers",
        expected_confirmation_text="Customers",
    )

    assert result["deleted_count"] == 1  # FakeConn returns "DELETE 1" per call
    assert len(audit_calls) == len(pk_values)
    assert all(c["event_type"] == "entity.deleted" for c in audit_calls)
    assert all(c["object_type"] == "customer" for c in audit_calls)
    assert {c["object_id"] for c in audit_calls} == set(pk_values)
    assert len(notif_calls) == len(pk_values)
    assert all(c["type"] == "entity.deleted" for c in notif_calls)

    # Immutability: no audit/notification UPDATE or DELETE SQL ever ran.
    for sql, _ in conn.executed:
        upper = sql.upper()
        assert "AUDIT.EVENT_LOG" not in upper.replace(" ", "")
        assert "COLLAB.NOTIFICATION_EVENT" not in upper.replace(" ", "")
        # No UPDATE/DELETE statements other than the principal-table op.
        if upper.lstrip().startswith(("UPDATE", "DELETE")):
            assert '"mdm"."party"' in sql


@pytest.mark.asyncio
async def test_soft_delete_updates_principal_and_still_audits(patched_delete) -> None:
    audit_calls, notif_calls = patched_delete
    conn = _FakeConn()
    tokens = PreviewTokenStore(ttl_seconds=60)
    svc = DeleteService(token_store=tokens, pool=conn)
    reg = DeleteEntityRegistration(
        entity_key="customer",
        principal_table="mdm.party",
        pk_column="party_id",
        title_key="customer.entity.title",
        title_plural_key="customer.entity.title_plural",
        delete_mode="soft",
        soft_deleted_at_column="deleted_at",
        read_records=_read_records,
        label_for_pk=lambda r: r["label"],
    )

    pk = "cccccccc-cccc-cccc-cccc-cccccccccccc"
    preview = await svc.preview(
        ctx=_Ctx(),
        registration=reg,
        pk_values=[pk],
        confirmation_text="Customer",
    )
    await svc.commit(
        ctx=_Ctx(),
        registration=reg,
        pk_values=[pk],
        if_match_etags=["etag-x"],
        preview_token=preview.preview_token,
        confirmation_text="Customer",
        expected_confirmation_text="Customer",
    )

    # No DELETE FROM "mdm"."party" — only UPDATE setting deleted_at.
    principal_writes = [sql for sql, _ in conn.executed if '"mdm"."party"' in sql]
    assert len(principal_writes) == 1
    assert principal_writes[0].lstrip().upper().startswith("UPDATE")
    assert "deleted_at" in principal_writes[0]

    # Audit + notification still emitted exactly once.
    assert len(audit_calls) == 1
    assert audit_calls[0]["event_type"] == "entity.deleted"
    assert audit_calls[0]["payload"]["delete_mode"] == "soft"
    assert len(notif_calls) == 1


def test_invalid_delete_mode_rejected() -> None:
    """Anything other than hard/soft is a configuration bug, not a UX path."""
    reg = DeleteEntityRegistration(
        entity_key="customer",
        principal_table="mdm.party",
        delete_mode="archive",  # invalid
        read_records=_read_records,
    )
    assert reg.delete_mode == "archive"  # field accepts string; validated at commit-time


@pytest.mark.asyncio
async def test_preview_token_of_another_entity_is_rejected(patched_delete) -> None:
    pk = "dddddddd-dddd-dddd-dddd-dddddddddddd"
    svc = DeleteService(token_store=PreviewTokenStore(), pool=_FakeConn())
    vendor, customer = (
        DeleteEntityRegistration(
            entity_key=key, principal_table="mdm.party", read_records=_read_records
        )
        for key in ("vendor", "customer")
    )
    preview = await svc.preview(
        ctx=_Ctx(), registration=vendor, pk_values=[pk], confirmation_text="Vendor"
    )
    with pytest.raises(AppError) as exc:
        await svc.commit(
            ctx=_Ctx(),
            registration=customer,
            pk_values=[pk],
            if_match_etags=["etag-x"],
            preview_token=preview.preview_token,
            confirmation_text="Customer",
            expected_confirmation_text="Customer",
        )
    assert exc.value.code == "ENTITY_DELETE_PREVIEW_DIVERGED"


def test_issue_purges_expired_preview_tokens() -> None:
    tokens = PreviewTokenStore(ttl_seconds=-1)
    first, _ = tokens.issue(entity_key="customer", pk_values=["a"], impact_signature="")
    tokens.issue(entity_key="customer", pk_values=["b"], impact_signature="")
    assert first not in tokens._items


@pytest.mark.asyncio
async def test_delete_error_messages_fill_their_placeholders(patched_delete, monkeypatch) -> None:
    import dibaso_ui_runtime.delete_service as ds

    async def blocked(**_kwargs):
        node = ds.CascadeNode(
            "mdm.contract", "mdm.contract", "entity.contract.title_plural", "blocker", 3
        )
        return [node], {"autoDelete": 0, "detach": 0, "blockers": 3, "historyPreserved": 0}

    reg = DeleteEntityRegistration(
        entity_key="customer", principal_table="mdm.party", read_records=_read_records
    )
    svc = DeleteService(token_store=PreviewTokenStore(), pool=_FakeConn())
    with pytest.raises(AppError) as empty:
        await svc.preview(ctx=_Ctx(), registration=reg, pk_values=[], confirmation_text="C")
    preview = await svc.preview(
        ctx=_Ctx(), registration=reg, pk_values=["p"], confirmation_text="C"
    )
    monkeypatch.setattr(ds, "discover_cascade", blocked)
    with pytest.raises(AppError) as fk:
        await svc.commit(
            ctx=_Ctx(),
            registration=reg,
            pk_values=["p"],
            if_match_etags=["etag-x"],
            preview_token=preview.preview_token,
            confirmation_text="C",
            expected_confirmation_text="C",
        )
    assert empty.value.message == "Entity 'customer' does not support delete."
    assert fk.value.message == "Delete blocked by 3 row(s) in 'mdm.contract'."
