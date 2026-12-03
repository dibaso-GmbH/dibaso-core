"""Plan 100 P6 — DEFERRABLE FK conversion for entities supporting PK rename

Revision ID: 0007
Revises: 0006
Create Date: 2026-05-28 00:00:00

DRAFT — NOT YET APPLIED. Authored as part of executing
``_devel/100_ui_runtime_ownership_cutover_plan.yaml`` P6. Review and
sign-off required before this migration is included in a release.

The generic UI runtime PK-rename path (see ``customer_ui_plugin._CustomerRename``
and ``dibaso_ui_runtime.fk_discovery``) runs the rewrite inside a single
transaction with ``SET CONSTRAINTS ALL DEFERRED``. This requires every FK
pointing at the parent table (``mdm.party`` for the customer entity) to be
declared ``DEFERRABLE``. By default Postgres declares FKs ``NOT DEFERRABLE``,
which would cause the rename txn to fail with::

    ERROR: cannot use a non-deferrable foreign key constraint

The ``ui.entity_identifier_alias`` table itself is created via
``infra/postgres/initdb/01_base.sql`` (with RLS) for fresh tenants. No
DDL for that table is needed here.

What this migration does:
  * For every FK on a child table that references ``mdm.party(party_id)``
    or ``mdm.party(party_id, tenant_id)``, drop + recreate the constraint
    as ``DEFERRABLE INITIALLY IMMEDIATE`` (semantics unchanged outside a
    SET CONSTRAINTS ALL DEFERRED block).
  * Idempotent: skips constraints already marked deferrable.
  * Preserves ``ON DELETE`` / ``ON UPDATE`` actions discovered via
    ``pg_constraint``.

What this migration deliberately does NOT do:
  * Touch append-only history tables (``audit.event_log``,
    ``collab.notification_event``) — they hold immutable references
    resolved via ``ui.entity_identifier_alias`` after rename.
  * Add the alias table itself (already in initdb SQL).
  * Convert every FK in the database — only those pointing at
    rename-enabled parents.

Rollout order (documented in libs/dibaso_ui_runtime/README.md):
  1. Apply this migration in a maintenance window (DDL takes an
     ACCESS EXCLUSIVE lock per child table; brief for normal sizes).
  2. Verify ``DIBASO_SKIP_FK_DEFERRABILITY_CHECK`` is unset.
  3. Restart core_api so registration-time
     ``ensure_deferrable_fks`` succeeds.
"""

from __future__ import annotations

from alembic import op

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None

# Parent tables whose FKs must become DEFERRABLE.
# Add a row here when registering a new entity with pk_rename_enabled=True.
RENAME_ENABLED_PARENTS: list[tuple[str, str]] = [
    ("mdm", "party"),
]


def upgrade() -> None:
    # Plan 120 P3 — pre-flight: emit RAISE NOTICE with the count of
    # non-deferrable FKs we are about to alter. Visible in alembic
    # output for operators to confirm the rollout scope.
    for parent_schema, parent_table in RENAME_ENABLED_PARENTS:
        op.execute(  # nosemgrep: python.sqlalchemy.security.sqlalchemy-execute-raw-query -- identifiers from the RENAME_ENABLED_PARENTS constant
            f"""
            DO $preflight$
            DECLARE
                affected INT;
            BEGIN
                SELECT count(*) INTO affected
                FROM pg_constraint c
                JOIN pg_class parent ON parent.oid = c.confrelid
                JOIN pg_namespace pns ON pns.oid = parent.relnamespace
                WHERE c.contype = 'f'
                  AND pns.nspname = '{parent_schema}'
                  AND parent.relname = '{parent_table}'
                  AND NOT c.condeferrable;
                RAISE NOTICE 'migration 0007 pre-flight: % non-deferrable FK(s) targeting %.%',
                             affected, '{parent_schema}', '{parent_table}';
            END
            $preflight$;
            """  # noqa: S608 -- identifiers from the RENAME_ENABLED_PARENTS constant
        )
    for parent_schema, parent_table in RENAME_ENABLED_PARENTS:
        op.execute(  # nosemgrep: python.sqlalchemy.security.sqlalchemy-execute-raw-query -- identifiers from the RENAME_ENABLED_PARENTS constant
            f"""
            DO $$
            DECLARE
                rec RECORD;
                cols_child   text;
                cols_parent  text;
                on_delete    text;
                on_update    text;
            BEGIN
                FOR rec IN
                    SELECT
                        c.oid           AS conoid,
                        c.conname       AS conname,
                        ns.nspname      AS child_schema,
                        cl.relname      AS child_table,
                        c.confdeltype   AS deltype,
                        c.confupdtype   AS updtype,
                        c.condeferrable AS deferrable
                    FROM pg_constraint c
                    JOIN pg_class cl       ON cl.oid = c.conrelid
                    JOIN pg_namespace ns   ON ns.oid = cl.relnamespace
                    JOIN pg_class parent   ON parent.oid = c.confrelid
                    JOIN pg_namespace pns  ON pns.oid = parent.relnamespace
                    WHERE c.contype = 'f'
                      AND pns.nspname = '{parent_schema}'
                      AND parent.relname = '{parent_table}'
                LOOP
                    IF rec.deferrable THEN
                        CONTINUE;
                    END IF;
                    -- Reassemble column lists for both sides.
                    SELECT string_agg(quote_ident(a.attname), ',' ORDER BY array_position(c.conkey, a.attnum))
                      INTO cols_child
                      FROM pg_constraint c
                      JOIN pg_attribute a ON a.attrelid = c.conrelid AND a.attnum = ANY(c.conkey)
                     WHERE c.oid = rec.conoid;
                    SELECT string_agg(quote_ident(a.attname), ',' ORDER BY array_position(c.confkey, a.attnum))
                      INTO cols_parent
                      FROM pg_constraint c
                      JOIN pg_attribute a ON a.attrelid = c.confrelid AND a.attnum = ANY(c.confkey)
                     WHERE c.oid = rec.conoid;
                    -- pg_constraint.confdeltype/confupdtype codes:
                    --   a=NO ACTION, r=RESTRICT, c=CASCADE, n=SET NULL, d=SET DEFAULT
                    on_delete := CASE rec.deltype
                        WHEN 'c' THEN 'ON DELETE CASCADE'
                        WHEN 'r' THEN 'ON DELETE RESTRICT'
                        WHEN 'n' THEN 'ON DELETE SET NULL'
                        WHEN 'd' THEN 'ON DELETE SET DEFAULT'
                        ELSE 'ON DELETE NO ACTION'
                    END;
                    on_update := CASE rec.updtype
                        WHEN 'c' THEN 'ON UPDATE CASCADE'
                        WHEN 'r' THEN 'ON UPDATE RESTRICT'
                        WHEN 'n' THEN 'ON UPDATE SET NULL'
                        WHEN 'd' THEN 'ON UPDATE SET DEFAULT'
                        ELSE 'ON UPDATE NO ACTION'
                    END;

                    EXECUTE format(
                        'ALTER TABLE %I.%I DROP CONSTRAINT %I',
                        rec.child_schema, rec.child_table, rec.conname
                    );
                    EXECUTE format(
                        'ALTER TABLE %I.%I ADD CONSTRAINT %I FOREIGN KEY (%s) '
                        'REFERENCES %I.%I (%s) %s %s DEFERRABLE INITIALLY IMMEDIATE',
                        rec.child_schema, rec.child_table, rec.conname,
                        cols_child,
                        '{parent_schema}', '{parent_table}',
                        cols_parent,
                        on_delete, on_update
                    );
                END LOOP;
            END$$;
            """  # noqa: S608 -- identifiers from the RENAME_ENABLED_PARENTS constant
        )


def downgrade() -> None:
    # Intentionally a no-op. Reverting to NOT DEFERRABLE would re-introduce
    # the rename failure mode for any tenant that has run a PK rename in
    # the interim. If rollback is truly required, run a custom script that
    # also clears `ui.entity_identifier_alias` rows.
    pass
