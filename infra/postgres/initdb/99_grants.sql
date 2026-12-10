-- 99_grants.sql
-- Final-pass GRANTs for the non-superuser ``dibaso_app`` role created in
-- ``01_base.sql``. Run last so every schema/table created by the preceding
-- init scripts is already present.
--
-- Purpose: enable RLS-isolation tests (and production app connections that
-- choose to ``SET ROLE dibaso_app``) to exercise tenant isolation. Postgres
-- bypasses RLS for superusers and table owners even with FORCE RLS, so the
-- only way to *prove* isolation is to operate as a non-superuser, non-owner
-- role that has explicit DML privileges.

DO $$
DECLARE
  s text;
  r text;
BEGIN
  FOREACH r IN ARRAY ARRAY['dibaso_app','dibaso_worker']
  LOOP
    FOREACH s IN ARRAY ARRAY['auth','workflow','platform','audit','collab','core','mdm','ui']
    LOOP
      IF EXISTS (SELECT 1 FROM pg_namespace WHERE nspname = s) THEN
        EXECUTE format('GRANT USAGE ON SCHEMA %I TO %I', s, r);
        EXECUTE format('GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA %I TO %I', s, r);
        EXECUTE format('GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA %I TO %I', s, r);
        EXECUTE format('GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA %I TO %I', s, r);
        EXECUTE format('ALTER DEFAULT PRIVILEGES IN SCHEMA %I GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO %I', s, r);
        EXECUTE format('ALTER DEFAULT PRIVILEGES IN SCHEMA %I GRANT USAGE, SELECT ON SEQUENCES TO %I', s, r);
        EXECUTE format('ALTER DEFAULT PRIVILEGES IN SCHEMA %I GRANT EXECUTE ON FUNCTIONS TO %I', s, r);
      END IF;
    END LOOP;
  END LOOP;
END
$$;

-- The audit log is insert-only for the roles that write it (same as Alembic 0025).
REVOKE UPDATE, DELETE ON audit.event_log FROM dibaso_app, dibaso_worker;
