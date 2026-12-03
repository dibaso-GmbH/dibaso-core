"""add notes column to mdm.customer_profile_ext

Revision ID: 20260226_0001
Revises:
Create Date: 2026-02-26 00:01:00

"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "20260226_0001"
down_revision = "0008"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "customer_profile_ext", sa.Column("notes", sa.Text(), nullable=True), schema="mdm"
    )


def downgrade() -> None:
    op.drop_column("customer_profile_ext", "notes", schema="mdm")
