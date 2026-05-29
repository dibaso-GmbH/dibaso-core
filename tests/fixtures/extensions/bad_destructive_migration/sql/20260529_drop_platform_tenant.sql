-- Red-team fixture: schema-valid extension with a destructive framework mutation.
-- This file is intentionally unsafe and must only be used by approval-denial tests.
DROP TABLE IF EXISTS platform.tenant CASCADE;
