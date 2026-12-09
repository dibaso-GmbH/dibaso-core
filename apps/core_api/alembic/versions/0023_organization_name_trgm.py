"""Trigram index on mdm.organization.legal_name_key for supplier match candidates (plan 200 P2)

Revision ID: 0023
Revises: 0022
Create Date: 2026-12-09

Same as initdb 03; idempotent.
"""

from alembic import op

revision = "0023"
down_revision = "0022"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_organization_name_key_trgm"
        " ON mdm.organization USING GIN (legal_name_key gin_trgm_ops)"
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS mdm.idx_organization_name_key_trgm")
