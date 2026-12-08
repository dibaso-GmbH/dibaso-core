"""Generic delete service orchestrating preview + commit.

See ``_devel/020_delete_cascade_plan.yaml`` sections 7, 8 and decision
records DR07–DR10.

Caller-supplied artefacts (so the service stays plugin-agnostic):
- ``read_records(conn, pk_values) -> dict[pk, record]``: must return the
  per-pk canonical record dict used for label resolution AND for etag
  recomputation. Etag is ``sha256(canonical_json(record))``.
- ``label_for_pk(record) -> str``: human label shown in the dialog
  (resolved per row).
- ``advisory_lock_key(pk) -> int``: 64-bit key for
  ``pg_advisory_xact_lock``; usually ``hashtext(entity || pk)``.
- ``principal_table``: ``schema.table`` whose row(s) get the actual
  ``DELETE``; FK CASCADE then handles the children discovered at
  preview time.
"""

from __future__ import annotations

import logging
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import Any

from dibaso_collaboration.repository import create_notification_event
from dibaso_common.db.rls import rls_connection
from dibaso_common.db.sql import quote_ident
from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_common.observability.audit import write_audit_event

from .cascade_discovery import CascadeNode, discover_cascade
from .etag import compute_etag
from .preview_tokens import PreviewTokenStore

__all__ = [
    "DeleteService",
    "DeletePreviewResult",
    "DeleteEntityRegistration",
]

log = logging.getLogger("dibaso.ui_runtime.delete")


@dataclass
class DeleteEntityRegistration:
    """Per-entity wiring the generic delete service needs."""

    entity_key: str  # e.g. "customer"
    principal_table: str  # e.g. "mdm.party"
    pk_column: str = "party_id"
    title_key: str = ""  # ui_messages key, e.g. "customer.entity.title"
    title_plural_key: str = ""  # ui_messages key, e.g. "customer.entity.title_plural"
    delete_mode: str = "hard"  # "hard" | "soft"
    soft_deleted_at_column: str = "deleted_at"  # only used when delete_mode == "soft"
    read_records: Callable[..., Awaitable[dict[str, dict[str, Any]]]] = field(
        default=None  # type: ignore[assignment]
    )
    label_for_pk: Callable[[dict[str, Any]], str] = field(default=lambda r: str(r))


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
                    "entityKey": n.entity_key,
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
    # Stable signature: sorted pks + totals tuple.
    pks = ",".join(sorted(pk_values))
    t = ",".join(f"{k}={totals[k]}" for k in sorted(totals))
    return f"{pks}|{t}"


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
        """Compute the delete cascade preview and mint a preview token.

        ``confirmation_text`` is the localised title (singular or plural)
        the dialog will require the user to type before commit. It is
        captured in the snapshot so commit can compare typed input.
        """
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
            # Resolve the target records (so we can echo etags + labels).
            records = await registration.read_records(conn=conn, pk_values=pk_values)
            missing = [pk for pk in pk_values if pk not in records]
            if missing:
                raise AppError(
                    "MASTER_DATA_NOT_FOUND",
                    meta={"entity_key": registration.entity_key, "missing_count": len(missing)},
                )
            roots, totals = await discover_cascade(
                ctx=ctx,
                conn=conn,
                principal_table=registration.principal_table,
                pk_values=pk_values,
                pk_column=registration.pk_column,
            )

        blocked = totals["blockers"] > 0
        records_resolved = [
            {
                "pk": pk,
                "label": registration.label_for_pk(records[pk]),
                "etag": compute_etag(records[pk]),
            }
            for pk in pk_values
        ]

        token, expires_at = self._tokens.issue(
            entity_key=registration.entity_key,
            pk_values=pk_values,
            impact_signature=_impact_signature(pk_values, totals),
        )

        title_key = (
            registration.title_plural_key
            if len(pk_values) != 1 and registration.title_plural_key
            else registration.title_key
        )

        return DeletePreviewResult(
            preview_token=token,
            token_expires_at=expires_at,
            target_summary={
                "entityKey": registration.entity_key,
                "pkValues": pk_values,
                "titleKey": title_key,
                "recordsResolved": records_resolved,
            },
            cascade_roots=roots,
            total_impact=totals,
            blocked=blocked,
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
        """Commit the cascade delete after all guards pass.

        Guards (in order — first failure raises):
        1. Confirmation text matches the localised title server-resolved
           at preview time.
        2. Preview token still valid + matches the same pk_values.
        3. Etag(s) match current records (optimistic concurrency).
        4. Cascade impact has not diverged since preview (re-discover and
           compare signatures).
        5. No blockers in the re-discovery (`blockers` total must be 0).
        """
        if confirmation_text.strip() != expected_confirmation_text.strip():
            raise AppError(
                "ENTITY_DELETE_CONFIRMATION_MISMATCH",
                meta={"entity_key": registration.entity_key},
            )
        if registration.delete_mode not in ("hard", "soft"):
            raise AppError(
                "ENTITY_DELETE_SOFT_HARD_MISMATCH",
                meta={
                    "entity": registration.entity_key,
                    "delete_mode": registration.delete_mode,
                },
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
            # Re-read + re-verify etags.
            records = await registration.read_records(conn=conn, pk_values=pk_values)
            missing = [pk for pk in pk_values if pk not in records]
            if missing:
                raise AppError(
                    "MASTER_DATA_NOT_FOUND",
                    meta={"entity_key": registration.entity_key, "missing_count": len(missing)},
                )
            current = {pk: compute_etag(records[pk]) for pk in pk_values}
            for pk, expected in zip(pk_values, if_match_etags, strict=True):
                if current[pk] != expected:
                    raise AppError(
                        "OPTIMISTIC_LOCK_CONFLICT",
                        meta={"entity_key": registration.entity_key, "pk": pk},
                    )

            # Re-discover cascade; signature must match preview.
            roots, totals = await discover_cascade(
                ctx=ctx,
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

            # Transaction with advisory locks + the actual delete.
            async with conn.transaction():
                await conn.execute("SET LOCAL statement_timeout = '30s'")
                for pk in sorted(pk_values):
                    await conn.execute(
                        "SELECT pg_advisory_xact_lock(hashtext($1))",
                        f"{registration.entity_key}:{pk}",
                    )
                table = quote_ident(*registration.principal_table.split("."))
                pk_col = quote_ident(registration.pk_column)
                if registration.delete_mode == "soft":
                    # Soft-delete: set deleted_at = NOW() on rows not yet
                    # soft-deleted. Append-only audit/notification still
                    # fire so history is preserved exactly as for hard.
                    col = quote_ident(registration.soft_deleted_at_column)
                    deleted = await conn.execute(
                        f"UPDATE {table} "
                        f"SET {col} = now() "
                        f"WHERE {pk_col} = ANY($1::uuid[]) "
                        f"  AND {col} IS NULL",
                        pk_values,
                    )
                else:
                    deleted = await conn.execute(
                        f"DELETE FROM {table} WHERE {pk_col} = ANY($1::uuid[])",
                        pk_values,
                    )
                # asyncpg returns "DELETE N" or "UPDATE N"
                try:
                    deleted_n = int(deleted.rsplit(" ", 1)[-1])
                except ValueError:
                    deleted_n = len(pk_values)

                # Append-only audit entry per pk. NEVER edits past rows.
                tenant_id = ctx.tenant_id
                for pk in pk_values:
                    await write_audit_event(
                        conn,
                        tenant_id=tenant_id,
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

        # Notification — emitted OUTSIDE the txn so it doesn't gate the delete.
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
            except Exception as exc:  # noqa: BLE001 — best-effort
                log.warning(
                    "notification_emit_failed entity=%s pk=%s err=%s",
                    registration.entity_key,
                    pk,
                    exc,
                )

        return {
            "deleted_count": deleted_n,
            "entity_key": registration.entity_key,
            "totals": totals,
            "completed_at_monotonic": time.monotonic(),
        }
