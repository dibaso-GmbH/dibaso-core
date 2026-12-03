"""baseline framework schema

Revision ID: 0001
Revises:
Create Date: 2026-03-26 00:00:00


For fresh Docker databases: run ``alembic stamp head`` instead.


Extension data migrations (customer_notes, customer_linkedin,
customer_vendor_bank_accounts) are managed by the CCF migrator
in examples/*/sql/ and are NOT part of this Alembic stream.
"""

from __future__ import annotations

from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


# ── Trigger SQL ──────────────────────────────────────────────────────────────

_TRIGGER_FN = """\
CREATE OR REPLACE FUNCTION mdm.person_phonetic_trigger_fn()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
  IF NEW.surname_norm IS NOT NULL THEN
    NEW.surname_dm          := daitch_mokotoff(NEW.surname_norm);
    NEW.surname_dmetaphone  := dmetaphone(NEW.surname_norm);
    NEW.surname_dmetaphone_alt := dmetaphone_alt(NEW.surname_norm);
  END IF;
  RETURN NEW;
END;
$$;
"""

_TRIGGER = """\
DO $$ BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM pg_trigger WHERE tgname = 'trg_person_phonetic'
  ) THEN
    CREATE TRIGGER trg_person_phonetic
      BEFORE INSERT OR UPDATE OF surname_norm
      ON mdm.person
      FOR EACH ROW
      EXECUTE FUNCTION mdm.person_phonetic_trigger_fn();
  END IF;
END $$;
"""


def upgrade() -> None:
    # ── PG extensions ────────────────────────────────────────────────────
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")
    op.execute("CREATE EXTENSION IF NOT EXISTS fuzzystrmatch")

    # ── Push subscription (platform) ─────────────────────────────────────
    op.execute("""
        CREATE TABLE IF NOT EXISTS platform.push_subscription (
            subscription_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            tenant_id uuid NOT NULL,
            principal_id uuid NOT NULL,
            principal_type text NOT NULL DEFAULT 'HUMAN',
            endpoint text NOT NULL,
            subscription_json jsonb NOT NULL,
            p256dh text NOT NULL,
            auth_secret text NOT NULL,
            expiration_time timestamptz NULL,
            device_info_json jsonb NOT NULL DEFAULT '{}'::jsonb,
            last_seen_at timestamptz NOT NULL DEFAULT now(),
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz NOT NULL DEFAULT now(),
            UNIQUE (tenant_id, principal_id, endpoint)
        )
    """)
    op.execute("""
        CREATE INDEX IF NOT EXISTS idx_platform_push_subscription_principal
        ON platform.push_subscription (tenant_id, principal_id, updated_at DESC)
    """)
    op.execute("ALTER TABLE platform.push_subscription ENABLE ROW LEVEL SECURITY")
    op.execute("""
        DO $$ BEGIN
          IF NOT EXISTS (
            SELECT 1 FROM pg_policies
            WHERE policyname = 'platform_push_subscription_self_access'
          ) THEN
            CREATE POLICY platform_push_subscription_self_access
              ON platform.push_subscription
              USING (
                tenant_id = auth.current_tenant_id()
                AND principal_id = auth.current_principal_id()
              )
              WITH CHECK (
                tenant_id = auth.current_tenant_id()
                AND principal_id = auth.current_principal_id()
              );
          END IF;
        END $$
    """)

    # ── Workflow trace columns ───────────────────────────────────────────
    op.execute("ALTER TABLE workflow.report_job ADD COLUMN IF NOT EXISTS request_id text")
    op.execute("ALTER TABLE workflow.report_job ADD COLUMN IF NOT EXISTS trace_id text")
    op.execute("ALTER TABLE workflow.hitl_request ADD COLUMN IF NOT EXISTS request_id text")
    op.execute("ALTER TABLE workflow.hitl_request ADD COLUMN IF NOT EXISTS trace_id text")

    # ── Phonetic / normalisation columns on mdm.person ───────────────────
    op.execute("ALTER TABLE mdm.person ADD COLUMN IF NOT EXISTS surname_norm text")
    op.execute("ALTER TABLE mdm.person ADD COLUMN IF NOT EXISTS given_names_norm text")
    op.execute("ALTER TABLE mdm.person ADD COLUMN IF NOT EXISTS given_name_tokens jsonb")
    op.execute("ALTER TABLE mdm.person ADD COLUMN IF NOT EXISTS surname_cologne text")
    op.execute("ALTER TABLE mdm.person ADD COLUMN IF NOT EXISTS surname_dm text[]")
    op.execute("ALTER TABLE mdm.person ADD COLUMN IF NOT EXISTS surname_dmetaphone text")
    op.execute("ALTER TABLE mdm.person ADD COLUMN IF NOT EXISTS surname_dmetaphone_alt text")
    op.execute("ALTER TABLE mdm.person ADD COLUMN IF NOT EXISTS title text")

    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_person_surname_cologne ON mdm.person (surname_cologne)"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_person_surname_dm ON mdm.person USING GIN (surname_dm)"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_person_surname_trgm ON mdm.person USING GIN (surname_norm gin_trgm_ops)"
    )

    op.execute(_TRIGGER_FN)
    op.execute(_TRIGGER)

    # ── Semantic place tables (GeoNames resolver) ────────────────────────
    op.execute("""
        CREATE TABLE IF NOT EXISTS mdm.semantic_place (
            place_id       BIGINT PRIMARY KEY,
            canonical_name TEXT NOT NULL,
            country_code   CHAR(2) NOT NULL,
            feature_class  CHAR(1),
            feature_code   VARCHAR(10),
            latitude       DOUBLE PRECISION,
            longitude      DOUBLE PRECISION
        )
    """)
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_semantic_place_cc ON mdm.semantic_place (country_code)"
    )

    op.execute("""
        CREATE TABLE IF NOT EXISTS mdm.semantic_place_alias (
            alias_id       BIGSERIAL PRIMARY KEY,
            place_id       BIGINT NOT NULL REFERENCES mdm.semantic_place(place_id),
            alias          TEXT NOT NULL,
            language_code  VARCHAR(10),
            is_preferred   BOOLEAN DEFAULT false,
            is_colloquial  BOOLEAN DEFAULT false,
            is_historic    BOOLEAN DEFAULT false,
            source         VARCHAR(20) DEFAULT 'geonames'
        )
    """)
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_place_alias_upper ON mdm.semantic_place_alias (UPPER(alias))"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_place_alias_place ON mdm.semantic_place_alias (place_id)"
    )

    # ── Norm version on location ─────────────────────────────────────────
    op.execute("ALTER TABLE mdm.location ADD COLUMN IF NOT EXISTS norm_version integer DEFAULT 1")


def downgrade() -> None:
    # ── Norm version ─────────────────────────────────────────────────────
    op.execute("ALTER TABLE mdm.location DROP COLUMN IF EXISTS norm_version")

    # ── Semantic place tables ────────────────────────────────────────────
    op.execute("DROP TABLE IF EXISTS mdm.semantic_place_alias")
    op.execute("DROP TABLE IF EXISTS mdm.semantic_place")

    # ── Phonetic trigger + columns ───────────────────────────────────────
    op.execute("DROP TRIGGER IF EXISTS trg_person_phonetic ON mdm.person")
    op.execute("DROP FUNCTION IF EXISTS mdm.person_phonetic_trigger_fn()")
    op.execute("DROP INDEX IF EXISTS mdm.idx_person_surname_trgm")
    op.execute("DROP INDEX IF EXISTS mdm.idx_person_surname_dm")
    op.execute("DROP INDEX IF EXISTS mdm.idx_person_surname_cologne")
    op.execute("ALTER TABLE mdm.person DROP COLUMN IF EXISTS title")
    op.execute("ALTER TABLE mdm.person DROP COLUMN IF EXISTS surname_dmetaphone_alt")
    op.execute("ALTER TABLE mdm.person DROP COLUMN IF EXISTS surname_dmetaphone")
    op.execute("ALTER TABLE mdm.person DROP COLUMN IF EXISTS surname_dm")
    op.execute("ALTER TABLE mdm.person DROP COLUMN IF EXISTS surname_cologne")
    op.execute("ALTER TABLE mdm.person DROP COLUMN IF EXISTS given_name_tokens")
    op.execute("ALTER TABLE mdm.person DROP COLUMN IF EXISTS given_names_norm")
    op.execute("ALTER TABLE mdm.person DROP COLUMN IF EXISTS surname_norm")

    # ── Workflow trace columns ───────────────────────────────────────────
    op.execute("ALTER TABLE workflow.hitl_request DROP COLUMN IF EXISTS trace_id")
    op.execute("ALTER TABLE workflow.hitl_request DROP COLUMN IF EXISTS request_id")
    op.execute("ALTER TABLE workflow.report_job DROP COLUMN IF EXISTS trace_id")
    op.execute("ALTER TABLE workflow.report_job DROP COLUMN IF EXISTS request_id")

    # ── Push subscription ────────────────────────────────────────────────
    op.execute(
        "DROP POLICY IF EXISTS platform_push_subscription_self_access ON platform.push_subscription"
    )
    op.execute("DROP INDEX IF EXISTS platform.idx_platform_push_subscription_principal")
    op.execute("DROP TABLE IF EXISTS platform.push_subscription")
