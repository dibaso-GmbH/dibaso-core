"""collab fan-out bookkeeping and mention lookup (plan 193 BUG-07, BUG-10)

Revision ID: 0017
Revises: 0014
Create Date: 2026-12-08

``collab.notification_event.fanned_out_at`` marks an event the job worker has fanned out, so
events without recipients no longer block the queue. Inbox rows are unique per recipient and
event; existing duplicates are merged into their oldest row first, delivery attempts included.
Events that already have inbox rows count as fanned out.

``collab.principal_link_types`` returns the link type of the given principals. It is SECURITY
DEFINER because the self-access policy of ``platform.principal_party_link`` hides other
principals from ``dibaso_app``, and the mention check needs exactly that. Only ``dibaso_app`` may
execute it. It is not scoped to the caller's tenant: no table on this head records a principal's
tenant, and the link row has none.
"""

from alembic import op

revision = "0017"
down_revision = "0014"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TEMP TABLE inbox_duplicate ON COMMIT DROP AS
        SELECT inbox_id, keep_id FROM (
            SELECT inbox_id, first_value(inbox_id) OVER w AS keep_id
            FROM collab.notification_inbox
            WINDOW w AS (PARTITION BY tenant_id, principal_id, event_id ORDER BY created_at, inbox_id)
        ) d WHERE inbox_id <> keep_id;
        UPDATE collab.notification_delivery_attempt a SET inbox_id = d.keep_id
        FROM inbox_duplicate d WHERE a.inbox_id = d.inbox_id;
        DELETE FROM collab.notification_inbox i USING inbox_duplicate d WHERE i.inbox_id = d.inbox_id;
        ALTER TABLE collab.notification_inbox
            ADD CONSTRAINT notification_inbox_recipient_event_key UNIQUE (tenant_id, principal_id, event_id);
        ALTER TABLE collab.notification_event ADD COLUMN fanned_out_at timestamptz NULL;
        UPDATE collab.notification_event e SET fanned_out_at = e.time
        WHERE EXISTS (SELECT 1 FROM collab.notification_inbox i WHERE i.event_id = e.event_id);
        CREATE INDEX idx_collab_notification_event_pending
            ON collab.notification_event (time) WHERE fanned_out_at IS NULL;
        CREATE FUNCTION collab.principal_link_types(principal_ids uuid[])
            RETURNS TABLE (principal_id uuid, link_type text)
            LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog
            AS $$ SELECT l.principal_id, l.link_type FROM platform.principal_party_link l
                  WHERE l.principal_id = ANY(principal_ids) $$;
        REVOKE ALL ON FUNCTION collab.principal_link_types(uuid[]) FROM PUBLIC;
        DO $$ BEGIN
            IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'dibaso_app') THEN
                GRANT EXECUTE ON FUNCTION collab.principal_link_types(uuid[]) TO dibaso_app;
            END IF;
        END $$;
    """)


def downgrade() -> None:
    op.execute("""
        DROP FUNCTION IF EXISTS collab.principal_link_types(uuid[]);
        DROP INDEX IF EXISTS collab.idx_collab_notification_event_pending;
        ALTER TABLE collab.notification_event DROP COLUMN IF EXISTS fanned_out_at;
        ALTER TABLE collab.notification_inbox DROP CONSTRAINT IF EXISTS notification_inbox_recipient_event_key;
    """)
