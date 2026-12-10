-- 01_base.sql
-- Base (framework) database primitives: auth session helpers, workflow checkpoints, audit log.
--
-- Consumers (e.g., proprietary ERP) should *extend* the DB by adding their own schemas,
-- tables, and RLS policies. Keep this file stable and backwards-compatible.

CREATE SCHEMA IF NOT EXISTS auth;
CREATE SCHEMA IF NOT EXISTS workflow;
CREATE SCHEMA IF NOT EXISTS platform;
CREATE SCHEMA IF NOT EXISTS audit;
CREATE SCHEMA IF NOT EXISTS collab;

-- A non-superuser application role used by RLS-isolation tests (and intended
-- for runtime app connections in deployments where the bootstrap user is a
-- superuser). Postgres bypasses RLS for superusers and for the table owner
-- even when ``FORCE ROW LEVEL SECURITY`` is set, so any test that wants to
-- exercise tenant isolation MUST connect (or ``SET ROLE``) as this role.
-- Schema-level GRANTs are issued by ``99_grants.sql`` after every schema has
-- been created by the preceding init scripts.
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'dibaso_app') THEN
    CREATE ROLE dibaso_app NOSUPERUSER NOBYPASSRLS NOCREATEDB NOCREATEROLE
      LOGIN PASSWORD 'dibaso_app';
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'dibaso_worker') THEN
    CREATE ROLE dibaso_worker NOSUPERUSER BYPASSRLS NOCREATEDB NOCREATEROLE
      LOGIN PASSWORD 'dibaso_worker';
  END IF;
END
$$;

-- Session helpers (tenant/principal are injected by the app per DB connection)
-- Example (asyncpg):
--   SELECT set_config('app.tenant_id', '<uuid>', true);
--   SELECT set_config('app.principal_id', '<uuid>', true);

CREATE OR REPLACE FUNCTION auth.current_tenant_id() RETURNS uuid AS $$
BEGIN
  RETURN NULLIF(current_setting('app.tenant_id', true), '')::uuid;
EXCEPTION WHEN others THEN
  RETURN NULL;
END;
$$ LANGUAGE plpgsql STABLE;

CREATE OR REPLACE FUNCTION auth.current_principal_id() RETURNS uuid AS $$
BEGIN
  RETURN NULLIF(current_setting('app.principal_id', true), '')::uuid;
EXCEPTION WHEN others THEN
  RETURN NULL;
END;
$$ LANGUAGE plpgsql STABLE;

-- Workflow state persistence (LangGraph / agent orchestration checkpoints)
CREATE TABLE IF NOT EXISTS workflow.checkpoint (
  id BIGSERIAL PRIMARY KEY,
  thread_id UUID NOT NULL,
  step_name TEXT NOT NULL DEFAULT 'unknown',
  state_schema_version INTEGER NOT NULL DEFAULT 1,
  state JSONB NOT NULL,
  status TEXT NOT NULL DEFAULT 'active',
  tenant_id UUID NOT NULL,
  principal_id UUID NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_workflow_checkpoint_tenant ON workflow.checkpoint(tenant_id);
CREATE INDEX IF NOT EXISTS idx_workflow_checkpoint_thread ON workflow.checkpoint(thread_id);

ALTER TABLE workflow.checkpoint ENABLE ROW LEVEL SECURITY;

CREATE POLICY workflow_checkpoint_tenant_isolation
  ON workflow.checkpoint
  USING (tenant_id = auth.current_tenant_id());

-- Tamper-evident audit/event log (application-level; can be exported/hashed externally)
CREATE TABLE IF NOT EXISTS audit.event_log (
  id BIGSERIAL PRIMARY KEY,
  occurred_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  tenant_id UUID NOT NULL,
  principal_id UUID NULL,
  actor_type TEXT NOT NULL,     -- HUMAN | AGENT | SYSTEM | PARTNER
  event_type TEXT NOT NULL,     -- e.g., "inventory.adjustment.created"
  object_type TEXT NULL,        -- e.g., "inventory_adjustment"
  object_id TEXT NULL,          -- external id
  payload JSONB NOT NULL DEFAULT '{}'::jsonb,
  trace_id TEXT NULL
);

CREATE INDEX IF NOT EXISTS idx_audit_event_log_tenant_time ON audit.event_log(tenant_id, occurred_at DESC);

ALTER TABLE audit.event_log ENABLE ROW LEVEL SECURITY;

CREATE POLICY audit_event_log_tenant_isolation
  ON audit.event_log
  USING (tenant_id = auth.current_tenant_id());


-- Report jobs (framework-owned async artifact generation)
CREATE TABLE IF NOT EXISTS workflow.report_job (
  tenant_id UUID NOT NULL,
  job_id UUID PRIMARY KEY,
  report_key TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'QUEUED',
  requested_by UUID NULL,
  params JSONB NOT NULL DEFAULT '{}'::jsonb,
  artifact_id TEXT NULL,
  request_id TEXT NULL,
  trace_id TEXT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_workflow_report_job_tenant ON workflow.report_job(tenant_id, created_at DESC);

ALTER TABLE workflow.report_job ENABLE ROW LEVEL SECURITY;

CREATE POLICY workflow_report_job_tenant_isolation
  ON workflow.report_job
  USING (tenant_id = auth.current_tenant_id());

-- HITL request state (framework-owned approval primitive)
CREATE TABLE IF NOT EXISTS workflow.hitl_request (
  tenant_id UUID NOT NULL,
  response_id UUID PRIMARY KEY,
  status TEXT NOT NULL DEFAULT 'PENDING',
  payload JSONB NOT NULL DEFAULT '{}'::jsonb,
  decided_by UUID NULL,
  decided_at TIMESTAMPTZ NULL,
  rejection_reason TEXT NULL,
  request_id TEXT NULL,
  trace_id TEXT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_workflow_hitl_request_tenant ON workflow.hitl_request(tenant_id, created_at DESC);

ALTER TABLE workflow.hitl_request ENABLE ROW LEVEL SECURITY;

CREATE POLICY workflow_hitl_request_tenant_isolation
  ON workflow.hitl_request
  USING (tenant_id = auth.current_tenant_id());

CREATE SCHEMA IF NOT EXISTS ui;

CREATE TABLE IF NOT EXISTS ui.role_profile (
  tenant_id uuid NOT NULL,
  role_key text NOT NULL,
  entity_key text NOT NULL,
  view_key text NOT NULL,
  payload jsonb NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, role_key, entity_key, view_key)
);

CREATE TABLE IF NOT EXISTS ui.user_view_preference (
  tenant_id uuid NOT NULL,
  principal_id uuid NOT NULL,
  entity_key text NOT NULL,
  view_key text NOT NULL,
  payload jsonb NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, principal_id, entity_key, view_key)
);

ALTER TABLE ui.role_profile ENABLE ROW LEVEL SECURITY;
ALTER TABLE ui.user_view_preference ENABLE ROW LEVEL SECURITY;

CREATE POLICY ui_role_profile_tenant_isolation ON ui.role_profile
  USING (tenant_id = auth.current_tenant_id())
  WITH CHECK (tenant_id = auth.current_tenant_id());

CREATE POLICY ui_user_view_preference_isolation ON ui.user_view_preference
  USING (tenant_id = auth.current_tenant_id() AND principal_id = auth.current_principal_id())
  WITH CHECK (tenant_id = auth.current_tenant_id() AND principal_id = auth.current_principal_id());

-- Omnibar command log (append-heavy, millions of rows per tenant)
CREATE TABLE IF NOT EXISTS ui.omnibar_command_log (
  log_id              uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id           uuid        NOT NULL,
  principal_id        uuid        NOT NULL,
  principal_name      text        NULL,
  created_at          timestamptz NOT NULL DEFAULT now(),
  original_query      text        NOT NULL,
  refined_query       text        NULL,
  query_parameters    jsonb       NOT NULL DEFAULT '{}'::jsonb,
  query_response_references jsonb NOT NULL DEFAULT '[]'::jsonb,
  visible_in_ui       boolean     NOT NULL DEFAULT true
);

CREATE INDEX IF NOT EXISTS idx_omnibar_log_user_history
  ON ui.omnibar_command_log (tenant_id, principal_id, created_at DESC);

-- Identifier alias table — preserves old PK / business-key lookups after
-- rename without mutating audit.event_log or collab.notification_event.
-- See _devel/010_execution_plan.yaml section 6 (DR05).
CREATE TABLE IF NOT EXISTS ui.entity_identifier_alias (
  tenant_id   uuid        NOT NULL,
  entity_key  text        NOT NULL,
  alias_kind  text        NOT NULL CHECK (alias_kind IN ('pk','business_key')),
  old_value   text        NOT NULL,
  new_value   text        NOT NULL,
  created_at  timestamptz NOT NULL DEFAULT now(),
  created_by  uuid        NOT NULL,
  PRIMARY KEY (tenant_id, entity_key, alias_kind, old_value)
);

ALTER TABLE ui.entity_identifier_alias ENABLE ROW LEVEL SECURITY;

CREATE POLICY ui_entity_identifier_alias_isolation ON ui.entity_identifier_alias
  USING (tenant_id = auth.current_tenant_id())
  WITH CHECK (tenant_id = auth.current_tenant_id());

CREATE INDEX IF NOT EXISTS idx_entity_identifier_alias_lookup
  ON ui.entity_identifier_alias (tenant_id, entity_key, old_value);

CREATE INDEX IF NOT EXISTS idx_omnibar_log_created_brin
  ON ui.omnibar_command_log USING BRIN (created_at);

CREATE INDEX IF NOT EXISTS idx_omnibar_log_visible
  ON ui.omnibar_command_log (tenant_id, principal_id, created_at DESC)
  WHERE visible_in_ui = true;

ALTER TABLE ui.omnibar_command_log ENABLE ROW LEVEL SECURITY;

CREATE POLICY omnibar_command_log_self_access ON ui.omnibar_command_log
  USING (tenant_id = auth.current_tenant_id() AND principal_id = auth.current_principal_id())
  WITH CHECK (tenant_id = auth.current_tenant_id() AND principal_id = auth.current_principal_id());


-- Core Composition Framework tables (framework-owned)
CREATE TABLE IF NOT EXISTS platform.extension_package (
  extension_id text NOT NULL,
  version text NOT NULL,
  kind text NOT NULL DEFAULT 'field_extension',
  manifest_json jsonb NOT NULL,
  sha256 text NOT NULL,
  status text NOT NULL DEFAULT 'AVAILABLE',
  created_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (extension_id, version)
);

CREATE TABLE IF NOT EXISTS platform.extension_bundle (
  bundle_id text NOT NULL,
  version text NOT NULL,
  manifest_json jsonb NOT NULL,
  sha256 text NOT NULL,
  status text NOT NULL DEFAULT 'AVAILABLE',
  created_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (bundle_id, version)
);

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
);

CREATE TABLE IF NOT EXISTS platform.extension_snapshot (
  snapshot_id uuid PRIMARY KEY,
  bundle_id text NOT NULL,
  bundle_version text NOT NULL,
  entity_snapshot_json jsonb NOT NULL,
  ui_snapshot_json jsonb NOT NULL,
  mcp_snapshot_json jsonb NOT NULL,
  security_snapshot_json jsonb NOT NULL,
  hash text NOT NULL,
  is_active boolean NOT NULL DEFAULT false,
  created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS ix_extension_snapshot_active
  ON platform.extension_snapshot (bundle_id) WHERE is_active;

CREATE TABLE IF NOT EXISTS platform.extension_activation (
  activation_id uuid PRIMARY KEY,
  tenant_id uuid NULL,
  bundle_id text NOT NULL,
  bundle_version text NOT NULL,
  status text NOT NULL DEFAULT 'PLANNED',
  activated_by uuid NULL,
  activated_at timestamptz NOT NULL DEFAULT now(),
  plan_id uuid NOT NULL,
  snapshot_id uuid NULL REFERENCES platform.extension_snapshot(snapshot_id),
  workflow_run_id uuid NULL
);

CREATE INDEX IF NOT EXISTS idx_extension_activation_workflow_run
  ON platform.extension_activation (workflow_run_id)
  WHERE workflow_run_id IS NOT NULL;

ALTER TABLE platform.extension_activation ENABLE ROW LEVEL SECURITY;
CREATE POLICY extension_activation_tenant_isolation ON platform.extension_activation
  USING (tenant_id IS NULL OR tenant_id = auth.current_tenant_id());

-- APPEND-ONLY approval ledger (plan 170 B1). INSERT-only; never UPDATE/DELETE.
CREATE TABLE IF NOT EXISTS platform.extension_approval_event (
  event_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  activation_id uuid NOT NULL,
  workflow_run_id uuid NULL,
  tenant_id uuid NULL,
  capsule_digest text NULL,
  decision text NOT NULL,
  gate text NOT NULL,
  actor_principal_id uuid NULL,
  reason text NULL,
  evidence_ref text NULL,
  data_json jsonb NOT NULL DEFAULT '{}'::jsonb,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_extension_approval_event_activation
  ON platform.extension_approval_event (activation_id, created_at);
CREATE INDEX IF NOT EXISTS idx_extension_approval_event_run
  ON platform.extension_approval_event (workflow_run_id)
  WHERE workflow_run_id IS NOT NULL;

ALTER TABLE platform.extension_approval_event ENABLE ROW LEVEL SECURITY;

CREATE POLICY extension_approval_event_tenant_isolation
  ON platform.extension_approval_event
  USING (tenant_id IS NULL OR tenant_id = auth.current_tenant_id());

CREATE TABLE IF NOT EXISTS platform.extension_test_run (
  test_run_id uuid PRIMARY KEY,
  plan_id uuid NOT NULL,
  suite_name text NOT NULL,
  status text NOT NULL DEFAULT 'QUEUED',
  results_json jsonb NOT NULL DEFAULT '{}'::jsonb,
  started_at timestamptz NULL,
  finished_at timestamptz NULL
);

-- Web push subscriptions (framework-owned PWA notification primitive)
CREATE TABLE IF NOT EXISTS platform.push_subscription (
  subscription_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id uuid NOT NULL,
  principal_id uuid NOT NULL,
  principal_type text NOT NULL DEFAULT 'HUMAN',
  endpoint text NOT NULL,
  subscription_json jsonb NOT NULL,
  p256dh text NOT NULL,
  auth_secret text NOT NULL,
  expiration_time timestamptz NULL,
  device_info_json jsonb NOT NULL DEFAULT '{}'::jsonb,
  last_seen_at timestamptz NOT NULL DEFAULT now(),
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (tenant_id, principal_id, endpoint)
);

CREATE INDEX IF NOT EXISTS idx_platform_push_subscription_principal
  ON platform.push_subscription (tenant_id, principal_id, updated_at DESC);

ALTER TABLE platform.push_subscription ENABLE ROW LEVEL SECURITY;

CREATE POLICY platform_push_subscription_self_access
  ON platform.push_subscription
  USING (
    tenant_id = auth.current_tenant_id()
    AND principal_id = auth.current_principal_id()
  )
  WITH CHECK (
    tenant_id = auth.current_tenant_id()
    AND principal_id = auth.current_principal_id()
  );


-- ══════════════════════════════════════════════════════════════════════════════
-- Query Catalog & Migration Ledger tables (vNext W1)
-- ══════════════════════════════════════════════════════════════════════════════

-- Tracks which SQL migrations have been applied per extension version.
CREATE TABLE IF NOT EXISTS platform.extension_migration_state (
  extension_id text NOT NULL,
  extension_version text NOT NULL,
  migration_id text NOT NULL,
  checksum text NOT NULL,
  applied_at timestamptz NOT NULL DEFAULT now(),
  applied_by_plan_id uuid NULL,
  status text NOT NULL DEFAULT 'APPLIED',
  PRIMARY KEY (extension_id, extension_version, migration_id)
);

-- Per-snapshot column metadata produced by the introspection pipeline.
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
);

CREATE INDEX IF NOT EXISTS idx_column_catalog_table
  ON platform.column_catalog (effective_snapshot_id, table_fqn);

-- Per-snapshot relationship (FK / join path) metadata.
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
);

-- Compiled, snapshot-aware read contracts.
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
);

CREATE INDEX IF NOT EXISTS idx_query_catalog_snapshot_key
  ON platform.query_catalog (effective_snapshot_id, query_key);

-- Immutable audit trail for query catalog status changes.
CREATE TABLE IF NOT EXISTS platform.query_catalog_audit (
  audit_id bigserial PRIMARY KEY,
  catalog_id uuid NOT NULL,
  previous_status text NOT NULL,
  new_status text NOT NULL,
  changed_by uuid NULL,
  reason text NULL,
  changed_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_query_catalog_audit_catalog
  ON platform.query_catalog_audit (catalog_id, changed_at DESC);

-- Externalised environment/service references for gateway queries.
CREATE TABLE IF NOT EXISTS platform.environment_reference (
  reference_key text PRIMARY KEY,
  environment text NOT NULL DEFAULT 'default',
  reference_type text NOT NULL DEFAULT 'url',
  value text NOT NULL,
  description text NOT NULL DEFAULT '',
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

-- One JSON value per tenant and key, changed by tenant admins and by approved workflows (same as Alembic 0024).
CREATE TABLE IF NOT EXISTS platform.tenant_setting (
  tenant_id uuid NOT NULL,
  key text NOT NULL,
  value jsonb NOT NULL,
  updated_by text NOT NULL,
  updated_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, key)
);

ALTER TABLE platform.tenant_setting ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_setting_tenant_isolation ON platform.tenant_setting;
CREATE POLICY tenant_setting_tenant_isolation ON platform.tenant_setting
  USING (tenant_id = auth.current_tenant_id());
