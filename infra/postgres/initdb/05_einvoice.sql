-- 05_einvoice.sql
-- E-invoice archive (plan 198 E1a), same as Alembic 0022: documents and their events are
-- append-only; the runtime roles hold SELECT and INSERT, no UPDATE or DELETE; tenant RLS.

CREATE SCHEMA IF NOT EXISTS einvoice;

CREATE TABLE IF NOT EXISTS einvoice.document (
  tenant_id uuid NOT NULL,
  document_id uuid NOT NULL DEFAULT gen_random_uuid(),
  direction text NOT NULL CHECK (direction IN ('in', 'out')),
  sha256 text NOT NULL,
  content bytea NOT NULL,
  decoded jsonb NOT NULL,
  received_by text NOT NULL,
  received_at timestamptz NOT NULL DEFAULT now(),
  retention_until date NOT NULL,
  PRIMARY KEY (tenant_id, document_id),
  UNIQUE (tenant_id, direction, sha256)
);

CREATE TABLE IF NOT EXISTS einvoice.event (
  tenant_id uuid NOT NULL,
  event_id uuid NOT NULL DEFAULT gen_random_uuid(),
  document_id uuid NOT NULL,
  kind text NOT NULL CHECK (kind IN ('validated', 'accepted', 'rejected')),
  data jsonb NOT NULL,
  report bytea NULL,
  recorded_by text NOT NULL,
  recorded_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, event_id),
  FOREIGN KEY (tenant_id, document_id) REFERENCES einvoice.document (tenant_id, document_id)
);

CREATE INDEX IF NOT EXISTS einvoice_event_document_idx ON einvoice.event (tenant_id, document_id);

ALTER TABLE einvoice.document ENABLE ROW LEVEL SECURITY;
ALTER TABLE einvoice.event ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS einvoice_document_tenant_isolation ON einvoice.document;
CREATE POLICY einvoice_document_tenant_isolation ON einvoice.document
  USING (tenant_id = auth.current_tenant_id());
DROP POLICY IF EXISTS einvoice_event_tenant_isolation ON einvoice.event;
CREATE POLICY einvoice_event_tenant_isolation ON einvoice.event
  USING (tenant_id = auth.current_tenant_id());

DO $$
DECLARE r text;
BEGIN
  FOR r IN SELECT rolname FROM pg_roles WHERE rolname IN ('dibaso_app', 'dibaso_worker')
  LOOP
    EXECUTE format('GRANT USAGE ON SCHEMA einvoice TO %I', r);
    EXECUTE format('GRANT SELECT, INSERT ON einvoice.document, einvoice.event TO %I', r);
  END LOOP;
END $$;
