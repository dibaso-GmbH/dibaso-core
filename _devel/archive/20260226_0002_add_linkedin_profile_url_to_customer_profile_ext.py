"""add linkedin_profile_url column to mdm.customer_profile_ext

Revision ID: 20260226_0002
Revises: 20260226_0001
Create Date: 2026-02-26 00:02:00

"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "20260226_0002"
down_revision = "20260226_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "customer_profile_ext",
        sa.Column("linkedin_profile_url", sa.Text(), nullable=True),
        schema="mdm",
    )


def downgrade() -> None:
    op.drop_column("customer_profile_ext", "linkedin_profile_url", schema="mdm")
