-- 02_demo_schema.sql
-- Demo domain schema (example ERP-ish tables). Safe to replace in downstream repos.

CREATE SCHEMA IF NOT EXISTS platform;
CREATE SCHEMA IF NOT EXISTS core;

-- Tenant directory (minimal framework-safe example).
CREATE TABLE IF NOT EXISTS platform.tenant (
  tenant_id uuid PRIMARY KEY,
  tenant_group_id uuid NULL,
  name text NOT NULL,
  status text NOT NULL DEFAULT 'ACTIVE',
  created_at timestamptz NOT NULL DEFAULT now()
);

ALTER TABLE platform.tenant ENABLE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON platform.tenant
  USING (tenant_id = auth.current_tenant_id())
  WITH CHECK (tenant_id = auth.current_tenant_id());

-- Example core tables (tenant-scoped)
CREATE TABLE IF NOT EXISTS core.items (
  tenant_id uuid NOT NULL,
  item_id text NOT NULL,
  sku text NOT NULL,
  description text NOT NULL,
  uom text NOT NULL DEFAULT 'EA',
  created_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, item_id)
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_items_tenant_sku
  ON core.items (tenant_id, sku);

CREATE TABLE IF NOT EXISTS core.inventory_ledger (
  tenant_id uuid NOT NULL,
  entry_id bigserial PRIMARY KEY,
  item_id text NOT NULL,
  warehouse_id text NOT NULL,
  quantity numeric(18,4) NOT NULL,
  posting_ts timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_inventory_ledger_tenant_item
  ON core.inventory_ledger (tenant_id, item_id, warehouse_id, posting_ts DESC);

CREATE TABLE IF NOT EXISTS core.unpaid_invoices (
  tenant_id uuid NOT NULL,
  invoice_id text NOT NULL,
  customer_id text NOT NULL,
  due_date date NOT NULL,
  amount numeric(18,2) NOT NULL,
  currency text NOT NULL DEFAULT 'EUR',
  status text NOT NULL DEFAULT 'OPEN',
  created_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, invoice_id)
);

-- Enable RLS (safe-by-default). All reads/writes require app.* context variables.
ALTER TABLE core.items ENABLE ROW LEVEL SECURITY;
ALTER TABLE core.inventory_ledger ENABLE ROW LEVEL SECURITY;
ALTER TABLE core.unpaid_invoices ENABLE ROW LEVEL SECURITY;

-- FORCE RLS so the policy is also enforced for the table owner (the
-- application's connection role). Without FORCE, Postgres bypasses RLS
-- for the owner role, which silently disables tenant isolation in
-- environments where the app connects as the schema owner.
ALTER TABLE core.items FORCE ROW LEVEL SECURITY;
ALTER TABLE core.inventory_ledger FORCE ROW LEVEL SECURITY;
ALTER TABLE core.unpaid_invoices FORCE ROW LEVEL SECURITY;

-- Policies (tenant isolation).
-- If auth.current_tenant_id() is NULL, these evaluate to FALSE (no access).
CREATE POLICY items_tenant_isolation ON core.items
  USING (tenant_id = auth.current_tenant_id())
  WITH CHECK (tenant_id = auth.current_tenant_id());

CREATE POLICY inventory_ledger_tenant_isolation ON core.inventory_ledger
  USING (tenant_id = auth.current_tenant_id())
  WITH CHECK (tenant_id = auth.current_tenant_id());

CREATE POLICY unpaid_invoices_tenant_isolation ON core.unpaid_invoices
  USING (tenant_id = auth.current_tenant_id())
  WITH CHECK (tenant_id = auth.current_tenant_id());
