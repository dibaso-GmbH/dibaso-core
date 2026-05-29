-- Package ownership ledger (plan 160 E0).
-- Framework-owned: applied via core Alembic revision 0009. This file is the
-- canonical DDL reference; the runtime applies it through Alembic, not by
-- sourcing this file directly.

CREATE SCHEMA IF NOT EXISTS platform;

CREATE TABLE IF NOT EXISTS platform.extension_artifact_ownership (
    extension_id      text        NOT NULL,
    extension_version text        NOT NULL,
    artifact_kind     text        NOT NULL,  -- 'migration'|'ui_label'|'error_code'
                                             -- |'metadata_patch'|'ui_control'
                                             -- |'mcp_tool'|'db_object'|'capability'
    artifact_key      text        NOT NULL,  -- e.g. 'customer.detail.title'
    checksum          text        NOT NULL DEFAULT '',  -- 'sha256:...'
    tenant_scope      text        NULL,      -- NULL = global
    activated_at      timestamptz NOT NULL DEFAULT now(),
    deactivated_at    timestamptz NULL,
    superseded_by     text        NULL,      -- extension_id@version
    PRIMARY KEY (extension_id, extension_version, artifact_kind, artifact_key, tenant_scope)
);

CREATE INDEX IF NOT EXISTS ix_artifact_ownership_lookup
    ON platform.extension_artifact_ownership (artifact_kind, artifact_key, tenant_scope);
