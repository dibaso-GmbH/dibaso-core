"""collab fan-out bookkeeping (plan 193 BUG-07)

Revision ID: 0017
Revises: 0014
Create Date: 2026-12-08

``collab.notification_event.fanned_out_at`` marks an event the job worker has fanned out, so
events without recipients no longer block the queue. Inbox rows are unique per recipient and
event; existing duplicates are merged into their oldest row first, delivery attempts included.
Events that already have inbox rows count as fanned out.
"""

from alembic import op

revision = "0017"
down_revision = "0014"
branch_labels = None
depends_on = None

_DUPLICATES = """
    SELECT inbox_id, first_value(inbox_id) OVER w AS keep_id
    FROM collab.notification_inbox
    WINDOW w AS (PARTITION BY tenant_id, principal_id, event_id ORDER BY created_at, inbox_id)
"""


def upgrade() -> None:
    op.execute(f"""
        UPDATE collab.notification_delivery_attempt a SET inbox_id = d.keep_id
        FROM ({_DUPLICATES}) d WHERE a.inbox_id = d.inbox_id AND d.inbox_id <> d.keep_id;
    """)
    op.execute(f"""
        DELETE FROM collab.notification_inbox i
        USING ({_DUPLICATES}) d WHERE i.inbox_id = d.inbox_id AND d.inbox_id <> d.keep_id;
    """)
    op.execute("""
        ALTER TABLE collab.notification_inbox
            ADD CONSTRAINT notification_inbox_recipient_event_key UNIQUE (tenant_id, principal_id, event_id);
        ALTER TABLE collab.notification_event ADD COLUMN fanned_out_at timestamptz NULL;
        UPDATE collab.notification_event e SET fanned_out_at = e.time
        WHERE EXISTS (SELECT 1 FROM collab.notification_inbox i WHERE i.event_id = e.event_id);
        CREATE INDEX idx_collab_notification_event_pending
            ON collab.notification_event (time) WHERE fanned_out_at IS NULL;
    """)


def downgrade() -> None:
    op.execute("""
        DROP INDEX IF EXISTS collab.idx_collab_notification_event_pending;
        ALTER TABLE collab.notification_event DROP COLUMN IF EXISTS fanned_out_at;
        ALTER TABLE collab.notification_inbox DROP CONSTRAINT IF EXISTS notification_inbox_recipient_event_key;
    """)
