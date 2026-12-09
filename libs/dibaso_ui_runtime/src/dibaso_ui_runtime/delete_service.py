"""Generic entity delete: RLS-bound cascade preview with a single-use token, then a guarded commit that audits and notifies."""

import logging
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

from dibaso_collaboration.repository import create_notification_event
from dibaso_common.db.rls import rls_connection
from dibaso_common.db.sql import ident_sql
from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_common.observability.audit import write_audit_event

from .cascade_discovery import CascadeNode, discover_cascade
from .etag import compute_etag
from .preview_tokens import PreviewTokenStore

log = logging.getLogger("dibaso.ui_runtime.delete")


@dataclass
class DeleteEntityRegistration:
    """Plugin wiring: ``read_records(conn=, pk_values=)`` returns ``{pk: record}`` for labels and etags."""

    entity_key: str
    principal_table: str
    read_records: Callable[..., Awaitable[dict[str, dict[str, Any]]]]
    pk_column: str = "party_id"
    title_key: str = ""
    title_plural_key: str = ""
    delete_mode: str = "hard"
    soft_deleted_at_column: str = "deleted_at"
    label_for_pk: Callable[[dict[str, Any]], str] = str

    def title_key_for(self, count: int) -> str:
        return self.title_plural_key if count != 1 and self.title_plural_key else self.title_key


@dataclass
class DeletePreviewResult:
    preview_token: str
    token_expires_at: float
    target_summary: dict[str, Any]
    cascade_roots: list[CascadeNode]
    total_impact: dict[str, int]
    blocked: bool
    confirmation_prompt: dict[str, str]

    def to_dict(self) -> dict[str, Any]:
        return {
            "previewToken": self.preview_token,
            "tokenExpiresAt": self.token_expires_at,
            "targetSummary": self.target_summary,
            "cascadeRoots": [
                {
                    "entityKey": n.table_name,
                    "tableName": n.table_name,
                    "labelKey": n.label_key,
                    "kind": n.kind,
                    "rowCount": n.row_count,
                    "children": [],
                }
                for n in self.cascade_roots
            ],
            "totalImpact": self.total_impact,
            "blocked": self.blocked,
            "confirmationPrompt": self.confirmation_prompt,
        }


def _impact_signature(pk_values: list[str], totals: dict[str, int]) -> str:
    return ",".join(sorted(pk_values)) + "|" + ",".join(f"{k}={totals[k]}" for k in sorted(totals))


async def _read_all(
    conn: Any, registration: DeleteEntityRegistration, pk_values: list[str]
) -> dict[str, dict[str, Any]]:
    records = await registration.read_records(conn=conn, pk_values=pk_values)
    missing = [pk for pk in pk_values if pk not in records]
    if missing:
        raise AppError(
            "MASTER_DATA_NOT_FOUND",
            meta={"entity_key": registration.entity_key, "missing_count": len(missing)},
        )
    return records


class DeleteService:
    def __init__(self, *, token_store: PreviewTokenStore, pool: Any) -> None:
        self._tokens = token_store
        self._pool = pool

    @log_call("preview")
    async def preview(
        self,
        *,
        ctx: Any,
        registration: DeleteEntityRegistration,
        pk_values: list[str],
        confirmation_text: str,
    ) -> DeletePreviewResult:
        """``confirmation_text`` is the localised title the user must type to commit."""
        if not pk_values:
            raise AppError(
                "ENTITY_DELETE_NOT_SUPPORTED",
                meta={
                    "reason": "pk_values is empty",
                    "entity": registration.entity_key,
                    "entity_key": registration.entity_key,
                },
            )
        async with rls_connection(self._pool, ctx) as conn:
            records = await _read_all(conn, registration, pk_values)
            roots, totals = await discover_cascade(
                conn=conn,
                principal_table=registration.principal_table,
                pk_values=pk_values,
                pk_column=registration.pk_column,
            )
        token, expires_at = self._tokens.issue(
            entity_key=registration.entity_key,
            pk_values=pk_values,
            impact_signature=_impact_signature(pk_values, totals),
        )
        return DeletePreviewResult(
            preview_token=token,
            token_expires_at=expires_at,
            target_summary={
                "entityKey": registration.entity_key,
                "pkValues": pk_values,
                "titleKey": registration.title_key_for(len(pk_values)),
                "recordsResolved": [
                    {
                        "pk": pk,
                        "label": registration.label_for_pk(records[pk]),
                        "etag": compute_etag(records[pk]),
                    }
                    for pk in pk_values
                ],
            },
            cascade_roots=roots,
            total_impact=totals,
            blocked=totals["blockers"] > 0,
            confirmation_prompt={
                "messageKey": "ui.delete.dialog.confirm_prompt",
                "requiredText": confirmation_text,
            },
        )

    @log_call("commit")
    async def commit(
        self,
        *,
        ctx: Any,
        registration: DeleteEntityRegistration,
        pk_values: list[str],
        if_match_etags: list[str],
        preview_token: str,
        confirmation_text: str,
        expected_confirmation_text: str,
    ) -> dict[str, Any]:
        """Delete once the confirmation text, preview token, etags and unchanged cascade impact all check out."""
        if confirmation_text.strip() != expected_confirmation_text.strip():
            raise AppError(
                "ENTITY_DELETE_CONFIRMATION_MISMATCH",
                meta={"entity_key": registration.entity_key},
            )
        if registration.delete_mode not in ("hard", "soft"):
            raise AppError(
                "ENTITY_DELETE_SOFT_HARD_MISMATCH",
                meta={"entity": registration.entity_key, "delete_mode": registration.delete_mode},
            )
        snap = self._tokens.consume(preview_token)
        if snap is None:
            raise AppError(
                "ENTITY_DELETE_PREVIEW_EXPIRED",
                meta={"entity_key": registration.entity_key},
            )
        if snap.entity_key != registration.entity_key or sorted(snap.pk_values) != sorted(
            pk_values
        ):
            raise AppError(
                "ENTITY_DELETE_PREVIEW_DIVERGED",
                meta={
                    "reason": "pk_values changed since preview",
                    "entity_key": registration.entity_key,
                },
            )
        if len(if_match_etags) != len(pk_values):
            raise AppError(
                "ENTITY_DELETE_CONFIRMATION_MISMATCH",
                meta={"reason": "If-Match count != pk_values count"},
            )

        async with rls_connection(self._pool, ctx) as conn:
            records = await _read_all(conn, registration, pk_values)
            for pk, expected in zip(pk_values, if_match_etags, strict=True):
                if compute_etag(records[pk]) != expected:
                    raise AppError(
                        "OPTIMISTIC_LOCK_CONFLICT",
                        meta={"entity_key": registration.entity_key, "pk": pk},
                    )
            roots, totals = await discover_cascade(
                conn=conn,
                principal_table=registration.principal_table,
                pk_values=pk_values,
                pk_column=registration.pk_column,
            )
            if totals["blockers"] > 0:
                blocker = next(n for n in roots if n.kind == "blocker" and n.row_count)
                raise AppError(
                    "ENTITY_DELETE_BLOCKED_BY_FK",
                    meta={
                        "entity_key": registration.entity_key,
                        "blocker_total": totals["blockers"],
                        "blocking_table": blocker.table_name,
                        "blocking_count": blocker.row_count,
                    },
                )
            if _impact_signature(pk_values, totals) != snap.impact_signature:
                raise AppError(
                    "ENTITY_DELETE_PREVIEW_DIVERGED",
                    meta={"reason": "cascade impact changed since preview"},
                )

            async with conn.transaction():
                await conn.execute("SET LOCAL statement_timeout = '30s'")
                for pk in sorted(pk_values):
                    await conn.execute(
                        "SELECT pg_advisory_xact_lock(hashtext($1))",
                        f"{registration.entity_key}:{pk}",
                    )
                table = tuple(registration.principal_table.split("."))
                sql = (
                    ident_sql(
                        "UPDATE {t} SET {c} = now() WHERE {pk} = ANY($1::uuid[]) AND {c} IS NULL",
                        t=table,
                        pk=registration.pk_column,
                        c=registration.soft_deleted_at_column,
                    )
                    if registration.delete_mode == "soft"
                    else ident_sql(
                        "DELETE FROM {t} WHERE {pk} = ANY($1::uuid[])",
                        t=table,
                        pk=registration.pk_column,
                    )
                )
                status = await conn.execute(sql, pk_values)
                for pk in pk_values:
                    await write_audit_event(
                        conn,
                        tenant_id=ctx.tenant_id,
                        actor_type=ctx.principal_type,
                        event_type="entity.deleted",
                        object_type=registration.entity_key,
                        object_id=pk,
                        principal_id=ctx.principal_id,
                        payload={
                            "entity_key": registration.entity_key,
                            "delete_mode": registration.delete_mode,
                            "auto_delete_total": totals["autoDelete"],
                            "history_preserved_total": totals["historyPreserved"],
                            "preview_token_consumed": True,
                        },
                    )

        for pk in pk_values:
            try:
                await create_notification_event(
                    self._pool,
                    ctx,
                    type="entity.deleted",
                    source=f"ui_runtime/delete/{registration.entity_key}",
                    tenant_id=ctx.tenant_id,
                    subject=f"{registration.entity_key} {pk} deleted",
                    resource_urn=f"urn:dibaso:entity:{pk}",
                    actor_principal_id=ctx.principal_id,
                    data_json={
                        "entity_key": registration.entity_key,
                        "pk": pk,
                        "delete_mode": registration.delete_mode,
                        "cascade_totals": totals,
                    },
                )
            except Exception as exc:
                log.warning(
                    "notification_emit_failed entity=%s pk=%s err=%s",
                    registration.entity_key,
                    pk,
                    exc,
                )

        return {
            "deleted_count": int(status.split()[-1]),
            "entity_key": registration.entity_key,
            "totals": totals,
            "completed_at_monotonic": time.monotonic(),
        }
