"""audit.event_log is insert-only for dibaso_app and dibaso_worker (plan 199 C2)

Revision ID: 0025
Revises: 0024
Create Date: 2026-12-10

The log holds what each model call carried (AI_DATA_CLEARANCE); a role that writes it cannot rewrite it.
"""

from alembic import op

revision = "0025"
down_revision = "0024"
branch_labels = None
depends_on = None

_SQL = """
DO $$
DECLARE r text;
BEGIN
  FOR r IN SELECT rolname FROM pg_roles WHERE rolname IN ('dibaso_app', 'dibaso_worker')
  LOOP
    EXECUTE format('{verb} UPDATE, DELETE ON audit.event_log {preposition} %I', r);
  END LOOP;
END $$;
"""


def upgrade() -> None:
    op.execute(_SQL.format(verb="REVOKE", preposition="FROM"))


def downgrade() -> None:
    op.execute(_SQL.format(verb="GRANT", preposition="TO"))
