"""extension snapshot is_active flag (plan 170 F1 schema-drift fix)

Revision ID: 0012
Revises: 0011
Create Date: 2026-05-30

``publish_snapshot`` toggles ``platform.extension_snapshot.is_active`` to mark
the runtime-active snapshot for a bundle, but the column was never part of the
canonical schema (only a hand-rolled test table defined it). A freshly migrated
database therefore failed snapshot publication during promotion. This adds the
column to the canonical schema so the approval workflow's promote step can
publish a snapshot and reach ACTIVE.
"""

from __future__ import annotations

from alembic import op

revision = "0012"
down_revision = "0011"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        ALTER TABLE platform.extension_snapshot
            ADD COLUMN IF NOT EXISTS is_active boolean NOT NULL DEFAULT false;
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS ix_extension_snapshot_active
            ON platform.extension_snapshot (bundle_id)
            WHERE is_active;
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS platform.ix_extension_snapshot_active;")
    op.execute(
        "ALTER TABLE platform.extension_snapshot DROP COLUMN IF EXISTS is_active;"
    )
