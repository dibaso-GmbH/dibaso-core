"""mdm.location.address_ref_checked_at (plan 192 P5)

Revision ID: 0020
Revises: 0019
Create Date: 2026-12-09

When the address-ref backfill last checked a location; a location without a ref, or with a retired
one, is checked again only after a newer reference load of its country.
"""

from __future__ import annotations

from alembic import op

revision = "0020"
down_revision = "0019"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        "ALTER TABLE mdm.location ADD COLUMN IF NOT EXISTS address_ref_checked_at timestamptz"
    )


def downgrade() -> None:
    op.execute("ALTER TABLE mdm.location DROP COLUMN IF EXISTS address_ref_checked_at")
