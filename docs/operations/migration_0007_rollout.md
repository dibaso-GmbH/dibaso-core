# Migration 0007 — Deferrable FKs for PK Rename

**Plan reference**: [_devel/archive/120_critical_review_remediation_plan.yaml](../../_devel/archive/120_critical_review_remediation_plan.yaml) phase P3.

## Purpose

Alembic revision `0007_deferrable_fk_for_pk_rename` converts every
foreign-key constraint targeting a *rename-enabled parent* (currently
`mdm.party`) into `DEFERRABLE INITIALLY IMMEDIATE`. This is a
prerequisite for `_CustomerRename.rename_pk` to mutate the parent PK
and propagate to child rows inside a single transaction without
violating constraints mid-statement.

## Pre-flight verification

Before applying, capture the count of non-deferrable FKs that the
migration will alter. Run against the target database:

```sql
SELECT count(*) AS non_deferrable_fks
FROM pg_constraint c
JOIN pg_class parent ON parent.oid = c.confrelid
JOIN pg_namespace pns ON pns.oid = parent.relnamespace
WHERE c.contype = 'f'
  AND pns.nspname = 'mdm'
  AND parent.relname = 'party'
  AND NOT c.condeferrable;
```

The migration's pre-flight `DO` block emits the same count via
`RAISE NOTICE` during `alembic upgrade head`; record it for the
maintenance ticket.

## Maintenance window estimate

* **Idle / dev**: < 1 second per FK. The `ALTER CONSTRAINT` is a
  catalog-only change on modern PostgreSQL (12+) when nothing else
  is holding the table.
* **Loaded prod**: each `ALTER TABLE` takes an ACCESS EXCLUSIVE lock
  on the child table — plan for a brief lock per child. With the
  current scope (FKs targeting `mdm.party`) the maintenance window
  is typically < 30 seconds at modest load. Schedule a 5-minute
  window to absorb lock-wait variance.

## Sign-off list

* [ ] DBA on call confirms maintenance window booked.
* [ ] Application team confirms no long-running transaction on
  `mdm.party` children (`mdm.person`, `mdm.party_role`,
  `mdm.party_location`, `mdm.customer_profile_ext`).
* [ ] Pre-flight FK count captured and pasted into the change ticket.
* [ ] Backup verified and rollback step rehearsed in staging.

## Rollback procedure

The migration's `downgrade()` reverses each constraint back to its
prior `NOT DEFERRABLE` state. To roll back:

```bash
cd apps/core_api
.venv/bin/python -m alembic downgrade -1
```

If `downgrade()` cannot run cleanly (e.g. a recorded business-key
rename has already exercised the deferred path), restore from the
pre-migration backup. Document this in the post-mortem.

## Post-migration verification

```sql
SELECT count(*) AS still_non_deferrable
FROM pg_constraint c
JOIN pg_class parent ON parent.oid = c.confrelid
JOIN pg_namespace pns ON pns.oid = parent.relnamespace
WHERE c.contype = 'f'
  AND pns.nspname = 'mdm'
  AND parent.relname = 'party'
  AND NOT c.condeferrable;
-- expected: 0
```

Then run the rename-path scenario:

```bash
.venv/bin/python tests/e2e/run_scenarios.py --scenarios scen_md_03
```

The scenario is skipped unless `DIBASO_FK_DEFERRABLE=1` is exported,
so this is also the gate for marking the rollout complete.

## See also

* [_devel/archive/100_ui_runtime_ownership_cutover_plan.yaml](../../_devel/archive/100_ui_runtime_ownership_cutover_plan.yaml) — the parent plan that introduced PK rename.
* [apps/core_api/alembic/versions/0007_deferrable_fk_for_pk_rename.py](../../apps/core_api/alembic/versions/0007_deferrable_fk_for_pk_rename.py)
