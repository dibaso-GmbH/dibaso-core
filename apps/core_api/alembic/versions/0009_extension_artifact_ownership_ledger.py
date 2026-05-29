"""extension artifact ownership ledger (plan 160 E0)

Revision ID: 0009
Revises: 20260226_0003
Create Date: 2026-05-28

Framework-owned ledger recording which extension owns each runtime artifact
(migration, UI label, error code, metadata patch, UI control, MCP tool, DB
object, capability) with checksum and tenant scope. Source for collision
detection, active-bundle serving, deactivation safety, and diagnostics.
"""

from __future__ import annotations

from alembic import op

revision = "0009"
down_revision = "20260226_0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE SCHEMA IF NOT EXISTS platform")
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS platform.extension_artifact_ownership (
            extension_id      text        NOT NULL,
            extension_version text        NOT NULL,
            artifact_kind     text        NOT NULL,
            artifact_key      text        NOT NULL,
            checksum          text        NOT NULL DEFAULT '',
            tenant_scope      text        NULL,
            activated_at      timestamptz NOT NULL DEFAULT now(),
            deactivated_at    timestamptz NULL,
            superseded_by     text        NULL,
            PRIMARY KEY (extension_id, extension_version, artifact_kind, artifact_key, tenant_scope)
        )
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS ix_artifact_ownership_lookup
            ON platform.extension_artifact_ownership (artifact_kind, artifact_key, tenant_scope)
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS platform.ix_artifact_ownership_lookup")
    op.execute("DROP TABLE IF EXISTS platform.extension_artifact_ownership")
