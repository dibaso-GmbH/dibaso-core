"""Package ownership ledger (plan 160 E0).

Conceptually like dpkg/rpm's local database: which extension owns each
migration id, UI label key, error code, metadata patch key, UI control,
MCP tool, DB object, and capability — with checksum and tenant scope.

The framework-owned SQL table lives in ``platform.extension_artifact_ownership``
(see ``libs/dibaso_composition/sql/ownership_ledger.sql``, applied via core
Alembic). This module provides the in-process model used for collision
detection, active-bundle serving, deactivation safety, and tests; the SQL
table is the durable projection written during activation.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Literal

ArtifactKind = Literal[
    "migration",
    "ui_label",
    "error_code",
    "metadata_patch",
    "ui_control",
    "mcp_tool",
    "db_object",
    "capability",
]


@dataclass(frozen=True)
class OwnershipRow:
    extension_id: str
    extension_version: str
    artifact_kind: ArtifactKind
    artifact_key: str
    checksum: str = ""
    tenant_scope: str | None = None
    superseded_by: str | None = None

    @property
    def pk(self) -> tuple[str, str, str, str, str | None]:
        return (
            self.extension_id,
            self.extension_version,
            self.artifact_kind,
            self.artifact_key,
            self.tenant_scope,
        )


class OwnershipLedger:
    """In-memory ownership ledger with collision detection."""

    def __init__(self) -> None:
        self._rows: dict[tuple, OwnershipRow] = {}
        # (artifact_kind, artifact_key, tenant_scope) -> "ext@ver"
        self._active_owner: dict[tuple, str] = {}

    def record(
        self,
        *,
        extension_id: str,
        extension_version: str,
        artifact_kind: ArtifactKind,
        artifact_key: str,
        checksum: str = "",
        tenant_scope: str | None = None,
    ) -> OwnershipRow:
        owner_ref = f"{extension_id}@{extension_version}"
        scope_key = (artifact_kind, artifact_key, tenant_scope)
        existing_owner = self._active_owner.get(scope_key)
        if existing_owner is not None and existing_owner != owner_ref:
            from dibaso_common.errors import AppError

            raise AppError(
                "EXT_I18N_COLLISION"
                if artifact_kind in {"ui_label", "error_code"}
                else "EXT_CONFLICT",
                meta={
                    "owner": owner_ref,
                    "artifact_kind": artifact_kind,
                    "artifact_key": artifact_key,
                    "conflicts_with": existing_owner,
                },
            )
        row = OwnershipRow(
            extension_id=extension_id,
            extension_version=extension_version,
            artifact_kind=artifact_kind,
            artifact_key=artifact_key,
            checksum=checksum,
            tenant_scope=tenant_scope,
        )
        self._rows[row.pk] = row
        self._active_owner[scope_key] = owner_ref
        return row

    def record_many(
        self,
        *,
        extension_id: str,
        extension_version: str,
        artifact_kind: ArtifactKind,
        keys: Iterable[str],
        checksums: dict[str, str] | None = None,
        tenant_scope: str | None = None,
    ) -> None:
        checksums = checksums or {}
        for key in keys:
            self.record(
                extension_id=extension_id,
                extension_version=extension_version,
                artifact_kind=artifact_kind,
                artifact_key=key,
                checksum=checksums.get(key, ""),
                tenant_scope=tenant_scope,
            )

    def owner_of(
        self, artifact_kind: ArtifactKind, artifact_key: str, tenant_scope: str | None = None
    ) -> str | None:
        return self._active_owner.get((artifact_kind, artifact_key, tenant_scope))

    def rows(self) -> list[OwnershipRow]:
        return list(self._rows.values())

    def rows_for(self, extension_id: str) -> list[OwnershipRow]:
        return [r for r in self._rows.values() if r.extension_id == extension_id]

    def supersede(self, *, old_extension_id: str, new_ref: str) -> int:
        """Mark every row owned by *old_extension_id* as superseded by *new_ref*."""
        count = 0
        for pk, row in list(self._rows.items()):
            if row.extension_id == old_extension_id and row.superseded_by is None:
                self._rows[pk] = OwnershipRow(
                    extension_id=row.extension_id,
                    extension_version=row.extension_version,
                    artifact_kind=row.artifact_kind,
                    artifact_key=row.artifact_key,
                    checksum=row.checksum,
                    tenant_scope=row.tenant_scope,
                    superseded_by=new_ref,
                )
                scope_key = (row.artifact_kind, row.artifact_key, row.tenant_scope)
                if (
                    self._active_owner.get(scope_key)
                    == f"{row.extension_id}@{row.extension_version}"
                ):
                    self._active_owner[scope_key] = new_ref
                count += 1
        return count

    def remove_owner(self, extension_id: str) -> int:
        """Delete all rows owned by *extension_id* (deactivation)."""
        removed = 0
        for pk, row in list(self._rows.items()):
            if row.extension_id == extension_id:
                del self._rows[pk]
                scope_key = (row.artifact_kind, row.artifact_key, row.tenant_scope)
                if (
                    self._active_owner.get(scope_key)
                    == f"{row.extension_id}@{row.extension_version}"
                ):
                    del self._active_owner[scope_key]
                removed += 1
        return removed
