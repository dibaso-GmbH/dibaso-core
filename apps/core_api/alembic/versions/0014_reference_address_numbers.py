"""reference address house-number forms (plan 192 P3)

Revision ID: 0014
Revises: 0013
Create Date: 2026-12-08

Every accepted spelling of an address's house number, so a country can offer several (Czech
"3/4", "4"). ``mdm.ref_address.house_number`` keeps the official form. The resolver starts from the
street key, so street names are indexed by key and addresses by street.
"""

from __future__ import annotations

from alembic import op

revision = "0014"
down_revision = "0013"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS mdm.ref_address_number (
            country char(2) NOT NULL,
            ref_address_id text NOT NULL,
            house_number text NOT NULL,
            PRIMARY KEY (country, ref_address_id, house_number),
            FOREIGN KEY (country, ref_address_id) REFERENCES mdm.ref_address (country, ref_address_id)
        );
        CREATE INDEX IF NOT EXISTS idx_ref_street_name_key
            ON mdm.ref_street_name (country, street_key);
        CREATE INDEX IF NOT EXISTS idx_ref_address_street
            ON mdm.ref_address (country, ref_street_id);
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DROP INDEX IF EXISTS mdm.idx_ref_address_street;
        DROP INDEX IF EXISTS mdm.idx_ref_street_name_key;
        DROP TABLE IF EXISTS mdm.ref_address_number;
        """
    )
