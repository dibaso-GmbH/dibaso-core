"""reference addresses and mdm.location.address_ref (plan 192 P2)

Revision ID: 0013
Revises: 0012
Create Date: 2026-12-08

Global reference tables (no tenant, no RLS) loaded by ``dibaso_address.importer`` from official
address registers, and the expand step for location identity: ``mdm.location.address_ref``
(``<CC>:<official id>``) is unique per tenant where set; ``address_hash`` stays for unresolved
addresses.
"""

from __future__ import annotations

from alembic import op

revision = "0013"
down_revision = "0012"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS mdm.ref_address_load (
            load_id bigserial PRIMARY KEY,
            country char(2) NOT NULL,
            source_kind text NOT NULL,
            source text NOT NULL,
            licence text NOT NULL,
            as_of timestamptz NOT NULL DEFAULT now(),
            address_count integer NOT NULL,
            retired_count integer NOT NULL
        );
        CREATE TABLE IF NOT EXISTS mdm.ref_address (
            country char(2) NOT NULL,
            ref_address_id text NOT NULL,
            ref_street_id text NOT NULL,
            house_number text NOT NULL,
            postcode text NOT NULL,
            locality text NOT NULL,
            municipality_code text NOT NULL,
            status text NOT NULL,
            retired_at timestamptz,
            load_id bigint NOT NULL REFERENCES mdm.ref_address_load (load_id),
            PRIMARY KEY (country, ref_address_id)
        );
        CREATE INDEX IF NOT EXISTS idx_ref_address_lookup
            ON mdm.ref_address (country, postcode, house_number);
        CREATE TABLE IF NOT EXISTS mdm.ref_street_name (
            country char(2) NOT NULL,
            ref_street_id text NOT NULL,
            name text NOT NULL,
            street_key text NOT NULL,
            PRIMARY KEY (country, ref_street_id, name)
        );
        ALTER TABLE mdm.location ADD COLUMN IF NOT EXISTS address_ref text;
        CREATE UNIQUE INDEX IF NOT EXISTS uq_location_address_ref
            ON mdm.location (tenant_id, address_ref) WHERE address_ref IS NOT NULL;
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DROP INDEX IF EXISTS mdm.uq_location_address_ref;
        ALTER TABLE mdm.location DROP COLUMN IF EXISTS address_ref;
        DROP TABLE IF EXISTS mdm.ref_street_name;
        DROP TABLE IF EXISTS mdm.ref_address;
        DROP TABLE IF EXISTS mdm.ref_address_load;
        """
    )
