"""einvoice.document and einvoice.event: the append-only e-invoice archive (plan 198 E1a)

Revision ID: 0022
Revises: 0021
Create Date: 2026-12-09

Same SQL as initdb 05_einvoice.sql, idempotent: documents and their events are insert-only for
dibaso_app and dibaso_worker, tenant RLS.
"""

from alembic import op

revision = "0022"
down_revision = "0021"
branch_labels = None
depends_on = None

_SQL = """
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
"""


def upgrade() -> None:
    op.execute(_SQL)


def downgrade() -> None:
    op.execute("DROP SCHEMA IF EXISTS einvoice CASCADE")
