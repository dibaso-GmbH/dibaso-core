-- 04_customer_role_example.sql
-- Example role-specific companion table for the Universal Party Model.
-- This gives the public framework a concrete, typed CUSTOMER role surface that later
-- extensions can target without polluting the generic party identity.

CREATE TABLE IF NOT EXISTS mdm.customer_profile_ext (
  tenant_id uuid NOT NULL,
  party_id uuid NOT NULL,
  customer_no text NOT NULL,
  delivery_instructions text NULL,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, party_id),
  UNIQUE (tenant_id, customer_no),
  FOREIGN KEY (tenant_id, party_id) REFERENCES mdm.party(tenant_id, party_id) ON DELETE CASCADE
);

ALTER TABLE mdm.customer_profile_ext ENABLE ROW LEVEL SECURITY;

CREATE POLICY mdm_customer_profile_ext_tenant_isolation
ON mdm.customer_profile_ext
USING (tenant_id = auth.current_tenant_id())
WITH CHECK (tenant_id = auth.current_tenant_id());
