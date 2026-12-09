"""Tenant RLS on the bank-account tables of revision 20260226_0003 (plan 193)

Revision ID: 0019
Revises: 0018
Create Date: 2026-12-09

dibaso_app already holds DML on them through the mdm default privileges of initdb, dibaso_worker
through 0018 and bypasses RLS.
"""

from alembic import op

revision = "0019"
down_revision = "0018"
branch_labels = None
depends_on = None

_TABLES = (
    "bank_account",
    "party_bank_account",
    "direct_debit_mandate",
    "payment_provider_link",
    "bank_reconciliation_profile",
)


def upgrade() -> None:
    for table in _TABLES:
        op.execute(f"ALTER TABLE mdm.{table} ENABLE ROW LEVEL SECURITY")
        op.execute(
            f"CREATE POLICY mdm_{table}_tenant_isolation ON mdm.{table} "
            "USING (tenant_id = auth.current_tenant_id())"
        )


def downgrade() -> None:
    for table in _TABLES:
        op.execute(f"DROP POLICY mdm_{table}_tenant_isolation ON mdm.{table}")
        op.execute(f"ALTER TABLE mdm.{table} DISABLE ROW LEVEL SECURITY")
