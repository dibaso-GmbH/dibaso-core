"""mdm.street_alias: steward-approved street spellings per tenant (plan 192 P6)

Revision ID: 0021
Revises: 0020
Create Date: 2026-12-09

Maps a tenant's street key (``street_key`` of an unresolved street line) to official streets, so
``dibaso_address.resolver.resolve`` matches it; one key may name a different street in each postcode. Tenant RLS like 0019; dibaso_app and dibaso_worker
hold DML through the mdm default privileges of initdb. Idempotent, because initdb 03 creates the
same table on fresh volumes.
"""

from alembic import op

revision = "0021"
down_revision = "0020"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS mdm.street_alias (
            tenant_id uuid NOT NULL,
            country char(2) NOT NULL,
            alias_key text NOT NULL,
            ref_street_id text NOT NULL,
            created_by text NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (tenant_id, country, alias_key, ref_street_id)
        )
        """
    )
    op.execute("ALTER TABLE mdm.street_alias ENABLE ROW LEVEL SECURITY")
    op.execute("DROP POLICY IF EXISTS mdm_street_alias_tenant_isolation ON mdm.street_alias")
    op.execute(
        "CREATE POLICY mdm_street_alias_tenant_isolation ON mdm.street_alias "
        "USING (tenant_id = auth.current_tenant_id())"
    )


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS mdm.street_alias")
