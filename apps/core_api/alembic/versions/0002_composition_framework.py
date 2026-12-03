"""composition framework tables

Revision ID: 0002
Revises: 0001
Create Date: 2026-03-26 00:00:00

Creates the Core Composition Framework (CCF) platform tables:
extension lifecycle, query catalog, column/relationship introspection,
migration state ledger, and environment references.

All DDL is idempotent (IF NOT EXISTS) so this migration is safe
to run on databases bootstrapped by infra/postgres/initdb/01_base.sql.

Extension DATA migrations (examples/*/sql/) are managed by the CCF
migrator and are NOT part of this Alembic stream.
"""

from __future__ import annotations

from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ── Extension lifecycle tables ───────────────────────────────────────

    op.execute("""
        CREATE TABLE IF NOT EXISTS platform.extension_package (
            extension_id text NOT NULL,
            version text NOT NULL,
            kind text NOT NULL DEFAULT 'field_extension',
            manifest_json jsonb NOT NULL,
            sha256 text NOT NULL,
            status text NOT NULL DEFAULT 'AVAILABLE',
            created_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (extension_id, version)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS platform.extension_bundle (
            bundle_id text NOT NULL,
            version text NOT NULL,
            manifest_json jsonb NOT NULL,
            sha256 text NOT NULL,
            status text NOT NULL DEFAULT 'AVAILABLE',
            created_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (bundle_id, version)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS platform.extension_plan (
            plan_id uuid PRIMARY KEY,
            bundle_id text NOT NULL,
            bundle_version text NOT NULL,
            resolved_order jsonb NOT NULL,
            conflicts_json jsonb NOT NULL,
            migration_plan_json jsonb NOT NULL,
            test_plan_json jsonb NOT NULL,
            effective_metadata_hash text NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now()
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS platform.extension_snapshot (
            snapshot_id uuid PRIMARY KEY,
            bundle_id text NOT NULL,
            bundle_version text NOT NULL,
            entity_snapshot_json jsonb NOT NULL,
            ui_snapshot_json jsonb NOT NULL,
            mcp_snapshot_json jsonb NOT NULL,
            security_snapshot_json jsonb NOT NULL,
            hash text NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now()
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS platform.extension_activation (
            activation_id uuid PRIMARY KEY,
            tenant_id uuid NULL,
            bundle_id text NOT NULL,
            bundle_version text NOT NULL,
            status text NOT NULL DEFAULT 'PLANNED',
            activated_by uuid NULL,
            activated_at timestamptz NOT NULL DEFAULT now(),
            plan_id uuid NOT NULL,
            snapshot_id uuid NULL REFERENCES platform.extension_snapshot(snapshot_id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS platform.extension_test_run (
            test_run_id uuid PRIMARY KEY,
            plan_id uuid NOT NULL,
            suite_name text NOT NULL,
            status text NOT NULL DEFAULT 'QUEUED',
            results_json jsonb NOT NULL DEFAULT '{}'::jsonb,
            started_at timestamptz NULL,
            finished_at timestamptz NULL
        )
    """)

    # ── Migration state ledger ───────────────────────────────────────────

    op.execute("""
        CREATE TABLE IF NOT EXISTS platform.extension_migration_state (
            extension_id text NOT NULL,
            extension_version text NOT NULL,
            migration_id text NOT NULL,
            checksum text NOT NULL,
            applied_at timestamptz NOT NULL DEFAULT now(),
            applied_by_plan_id uuid NULL,
            status text NOT NULL DEFAULT 'APPLIED',
            PRIMARY KEY (extension_id, extension_version, migration_id)
        )
    """)

    # ── Query catalog & introspection ────────────────────────────────────

    op.execute("""
        CREATE TABLE IF NOT EXISTS platform.column_catalog (
            effective_snapshot_id uuid NOT NULL REFERENCES platform.extension_snapshot(snapshot_id),
            table_fqn text NOT NULL,
            column_name text NOT NULL,
            column_type text NOT NULL,
            nullable boolean NOT NULL DEFAULT true,
            description text NOT NULL DEFAULT '',
            classification text NOT NULL DEFAULT 'INTERNAL',
            visibility_scope text NOT NULL DEFAULT 'TENANT_PUBLIC',
            default_masking_policy text NOT NULL DEFAULT 'NONE',
            field_owner_kind text NOT NULL DEFAULT 'core',
            field_owner_id text NULL,
            queryable boolean NOT NULL DEFAULT true,
            writable boolean NOT NULL DEFAULT false,
            created_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (effective_snapshot_id, table_fqn, column_name)
        )
    """)
    op.execute("""
        CREATE INDEX IF NOT EXISTS idx_column_catalog_table
        ON platform.column_catalog (effective_snapshot_id, table_fqn)
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS platform.relationship_catalog (
            effective_snapshot_id uuid NOT NULL REFERENCES platform.extension_snapshot(snapshot_id),
            relationship_id text NOT NULL,
            source_table_fqn text NOT NULL,
            source_column text NOT NULL,
            target_table_fqn text NOT NULL,
            target_column text NOT NULL,
            cardinality text NOT NULL DEFAULT 'many_to_one',
            depth_cost integer NOT NULL DEFAULT 1,
            description text NOT NULL DEFAULT '',
            created_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (effective_snapshot_id, relationship_id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS platform.query_catalog (
            catalog_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            effective_snapshot_id uuid NOT NULL REFERENCES platform.extension_snapshot(snapshot_id),
            query_key text NOT NULL,
            query_version_ordinal integer NOT NULL DEFAULT 1,
            query_class text NOT NULL DEFAULT 'lookup',
            sql_text text NOT NULL,
            param_spec jsonb NOT NULL DEFAULT '[]'::jsonb,
            sha256 text NOT NULL,
            query_revision_hash text NOT NULL,
            owner_kind text NOT NULL DEFAULT 'core',
            owner_id text NULL,
            projection_mode text NOT NULL DEFAULT 'LIVE_CORE_READ',
            bundle_mode text NOT NULL DEFAULT 'UNMANAGED_DEV',
            classification text NOT NULL DEFAULT 'INTERNAL',
            visibility_scope text NOT NULL DEFAULT 'TENANT_PUBLIC',
            required_capabilities jsonb NOT NULL DEFAULT '[]'::jsonb,
            approval_status text NOT NULL DEFAULT 'PENDING',
            approved_by uuid NULL,
            approved_at timestamptz NULL,
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz NOT NULL DEFAULT now(),
            UNIQUE (effective_snapshot_id, query_key, query_version_ordinal)
        )
    """)
    op.execute("""
        CREATE INDEX IF NOT EXISTS idx_query_catalog_snapshot_key
        ON platform.query_catalog (effective_snapshot_id, query_key)
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS platform.query_catalog_audit (
            audit_id bigserial PRIMARY KEY,
            catalog_id uuid NOT NULL,
            previous_status text NOT NULL,
            new_status text NOT NULL,
            changed_by uuid NULL,
            reason text NULL,
            changed_at timestamptz NOT NULL DEFAULT now()
        )
    """)
    op.execute("""
        CREATE INDEX IF NOT EXISTS idx_query_catalog_audit_catalog
        ON platform.query_catalog_audit (catalog_id, changed_at DESC)
    """)

    # ── Environment references ───────────────────────────────────────────

    op.execute("""
        CREATE TABLE IF NOT EXISTS platform.environment_reference (
            reference_key text PRIMARY KEY,
            environment text NOT NULL DEFAULT 'default',
            reference_type text NOT NULL DEFAULT 'url',
            value text NOT NULL,
            description text NOT NULL DEFAULT '',
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz NOT NULL DEFAULT now()
        )
    """)


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS platform.environment_reference")
    op.execute("DROP TABLE IF EXISTS platform.query_catalog_audit")
    op.execute("DROP TABLE IF EXISTS platform.query_catalog")
    op.execute("DROP TABLE IF EXISTS platform.relationship_catalog")
    op.execute("DROP TABLE IF EXISTS platform.column_catalog")
    op.execute("DROP TABLE IF EXISTS platform.extension_migration_state")
    op.execute("DROP TABLE IF EXISTS platform.extension_test_run")
    op.execute("DROP TABLE IF EXISTS platform.extension_activation")
    op.execute("DROP TABLE IF EXISTS platform.extension_snapshot")
    op.execute("DROP TABLE IF EXISTS platform.extension_plan")
    op.execute("DROP TABLE IF EXISTS platform.extension_bundle")
    op.execute("DROP TABLE IF EXISTS platform.extension_package")
