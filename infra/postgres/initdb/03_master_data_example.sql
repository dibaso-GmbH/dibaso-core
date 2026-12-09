-- 03_master_data_example.sql
-- Example: Master data & address management using the public dibaso-core framework.
-- This is intentionally simple and deterministic so it can be used as a reference implementation.

CREATE SCHEMA IF NOT EXISTS mdm;

CREATE TABLE IF NOT EXISTS mdm.party (
  tenant_id uuid NOT NULL,
  party_id uuid NOT NULL,
  party_type text NOT NULL CHECK (party_type IN ('PERSON','ORGANIZATION')),
  dedupe_status text NOT NULL DEFAULT 'UNVERIFIED',
  created_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, party_id)
);

CREATE TABLE IF NOT EXISTS mdm.person (
  tenant_id uuid NOT NULL,
  party_id uuid NOT NULL,
  first_name text NOT NULL,
  last_name text NOT NULL,
  full_name_key text NOT NULL,
  phonetic_tokens text[] NOT NULL DEFAULT ARRAY[]::text[],
  -- L3 phonetic / normalization fields
  surname_norm text NULL,
  given_names_norm text NULL,
  given_name_tokens jsonb NULL,
  surname_cologne text NULL,
  surname_dm text[] NULL,
  surname_dmetaphone text NULL,
  surname_dmetaphone_alt text NULL,
  title text NULL,
  PRIMARY KEY (tenant_id, party_id),
  FOREIGN KEY (tenant_id, party_id) REFERENCES mdm.party(tenant_id, party_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_person_name_key ON mdm.person (tenant_id, full_name_key);
CREATE INDEX IF NOT EXISTS idx_person_phonetic_tokens ON mdm.person USING GIN (phonetic_tokens);
CREATE INDEX IF NOT EXISTS idx_person_surname_cologne ON mdm.person (surname_cologne);
CREATE INDEX IF NOT EXISTS idx_person_surname_dm ON mdm.person USING GIN (surname_dm);
CREATE INDEX IF NOT EXISTS idx_person_surname_trgm ON mdm.person USING GIN (surname_norm gin_trgm_ops);

-- Trigger: auto-populate PG-native phonetic columns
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

CREATE TRIGGER trg_person_phonetic
  BEFORE INSERT OR UPDATE OF surname_norm
  ON mdm.person
  FOR EACH ROW
  EXECUTE FUNCTION mdm.person_phonetic_trigger_fn();

CREATE TABLE IF NOT EXISTS mdm.organization (
  tenant_id uuid NOT NULL,
  party_id uuid NOT NULL,
  legal_name text NOT NULL,
  legal_name_key text NOT NULL,
  vat_number text NULL,
  PRIMARY KEY (tenant_id, party_id),
  FOREIGN KEY (tenant_id, party_id) REFERENCES mdm.party(tenant_id, party_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_organization_name_key_trgm ON mdm.organization USING GIN (legal_name_key gin_trgm_ops);

CREATE TABLE IF NOT EXISTS mdm.party_role (
  tenant_id uuid NOT NULL,
  party_id uuid NOT NULL,
  role_code text NOT NULL,
  valid_from date NOT NULL DEFAULT current_date,
  valid_to date NULL,
  PRIMARY KEY (tenant_id, party_id, role_code, valid_from),
  FOREIGN KEY (tenant_id, party_id) REFERENCES mdm.party(tenant_id, party_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS mdm.location (
  tenant_id uuid NOT NULL,
  location_id uuid NOT NULL,
  country_code text NOT NULL,
  postal_code text NOT NULL,
  city text NOT NULL,
  street_line text NOT NULL,
  normalized_json jsonb NOT NULL,
  address_hash text NOT NULL,
  address_ref text NULL,
  address_ref_checked_at timestamptz NULL,
  norm_version integer NULL DEFAULT 1,
  created_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, location_id),
  UNIQUE (tenant_id, address_hash)
);

CREATE INDEX IF NOT EXISTS idx_location_address_hash ON mdm.location (tenant_id, address_hash);
CREATE UNIQUE INDEX IF NOT EXISTS uq_location_address_ref ON mdm.location (tenant_id, address_ref) WHERE address_ref IS NOT NULL;

CREATE TABLE IF NOT EXISTS mdm.party_location (
  tenant_id uuid NOT NULL,
  party_id uuid NOT NULL,
  location_id uuid NOT NULL,
  valid_from date NOT NULL DEFAULT current_date,
  valid_to date NULL,
  PRIMARY KEY (tenant_id, party_id, location_id, valid_from),
  FOREIGN KEY (tenant_id, party_id) REFERENCES mdm.party(tenant_id, party_id) ON DELETE CASCADE,
  FOREIGN KEY (tenant_id, location_id) REFERENCES mdm.location(tenant_id, location_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS mdm.party_relationship (
  tenant_id uuid NOT NULL,
  relationship_id uuid NOT NULL,
  from_party_id uuid NOT NULL,
  to_party_id uuid NOT NULL,
  relationship_type text NOT NULL,
  valid_from date NOT NULL DEFAULT current_date,
  valid_to date NULL,
  PRIMARY KEY (tenant_id, relationship_id)
);

-- Semantic place alias tables for GeoNames-based place resolution (L6)
CREATE TABLE IF NOT EXISTS mdm.semantic_place (
  place_id       BIGINT PRIMARY KEY,
  canonical_name TEXT NOT NULL,
  country_code   CHAR(2) NOT NULL,
  feature_class  CHAR(1),
  feature_code   VARCHAR(10),
  latitude       DOUBLE PRECISION,
  longitude      DOUBLE PRECISION
);
CREATE INDEX IF NOT EXISTS idx_semantic_place_cc ON mdm.semantic_place (country_code);

CREATE TABLE IF NOT EXISTS mdm.semantic_place_alias (
  alias_id       BIGSERIAL PRIMARY KEY,
  place_id       BIGINT NOT NULL REFERENCES mdm.semantic_place(place_id),
  alias          TEXT NOT NULL,
  language_code  VARCHAR(10),
  is_preferred   BOOLEAN DEFAULT false,
  is_colloquial  BOOLEAN DEFAULT false,
  is_historic    BOOLEAN DEFAULT false,
  source         VARCHAR(20) DEFAULT 'geonames'
);
CREATE INDEX IF NOT EXISTS idx_place_alias_upper ON mdm.semantic_place_alias (UPPER(alias));
CREATE INDEX IF NOT EXISTS idx_place_alias_place ON mdm.semantic_place_alias (place_id);

-- Official reference addresses, global (plan 192, migration 0013)
CREATE TABLE IF NOT EXISTS mdm.ref_address_load (
    load_id bigserial PRIMARY KEY,
    country char(2) NOT NULL,
    source_kind text NOT NULL,
    source text NOT NULL,
    licence text NOT NULL,
    as_of timestamptz NOT NULL DEFAULT now(),
    address_count integer NOT NULL,
    retired_count integer NOT NULL
);
CREATE TABLE IF NOT EXISTS mdm.ref_address (
    country char(2) NOT NULL,
    ref_address_id text NOT NULL,
    ref_street_id text NOT NULL,
    house_number text NOT NULL,
    postcode text NOT NULL,
    locality text NOT NULL,
    municipality_code text NOT NULL,
    status text NOT NULL,
    retired_at timestamptz,
    load_id bigint NOT NULL REFERENCES mdm.ref_address_load (load_id),
    PRIMARY KEY (country, ref_address_id)
);
CREATE INDEX IF NOT EXISTS idx_ref_address_lookup
    ON mdm.ref_address (country, postcode, house_number);
CREATE TABLE IF NOT EXISTS mdm.ref_street_name (
    country char(2) NOT NULL,
    ref_street_id text NOT NULL,
    name text NOT NULL,
    street_key text NOT NULL,
    PRIMARY KEY (country, ref_street_id, name)
);
CREATE TABLE IF NOT EXISTS mdm.ref_address_number (
    country char(2) NOT NULL,
    ref_address_id text NOT NULL,
    house_number text NOT NULL,
    PRIMARY KEY (country, ref_address_id, house_number),
    FOREIGN KEY (country, ref_address_id) REFERENCES mdm.ref_address (country, ref_address_id)
);
CREATE INDEX IF NOT EXISTS idx_ref_street_name_key
    ON mdm.ref_street_name (country, street_key);
CREATE INDEX IF NOT EXISTS idx_ref_address_street
    ON mdm.ref_address (country, ref_street_id);

-- Steward-approved street spellings per tenant (plan 192 P6, migration 0021)
CREATE TABLE IF NOT EXISTS mdm.street_alias (
    tenant_id uuid NOT NULL,
    country char(2) NOT NULL,
    alias_key text NOT NULL,
    ref_street_id text NOT NULL,
    created_by text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (tenant_id, country, alias_key, ref_street_id)
);

-- Tenant isolation via RLS
ALTER TABLE mdm.party ENABLE ROW LEVEL SECURITY;
ALTER TABLE mdm.person ENABLE ROW LEVEL SECURITY;
ALTER TABLE mdm.organization ENABLE ROW LEVEL SECURITY;
ALTER TABLE mdm.party_role ENABLE ROW LEVEL SECURITY;
ALTER TABLE mdm.location ENABLE ROW LEVEL SECURITY;
ALTER TABLE mdm.party_location ENABLE ROW LEVEL SECURITY;
ALTER TABLE mdm.party_relationship ENABLE ROW LEVEL SECURITY;
ALTER TABLE mdm.street_alias ENABLE ROW LEVEL SECURITY;

CREATE POLICY mdm_party_tenant_isolation ON mdm.party USING (tenant_id = auth.current_tenant_id()) WITH CHECK (tenant_id = auth.current_tenant_id());
CREATE POLICY mdm_person_tenant_isolation ON mdm.person USING (tenant_id = auth.current_tenant_id()) WITH CHECK (tenant_id = auth.current_tenant_id());
CREATE POLICY mdm_org_tenant_isolation ON mdm.organization USING (tenant_id = auth.current_tenant_id()) WITH CHECK (tenant_id = auth.current_tenant_id());
CREATE POLICY mdm_party_role_tenant_isolation ON mdm.party_role USING (tenant_id = auth.current_tenant_id()) WITH CHECK (tenant_id = auth.current_tenant_id());
CREATE POLICY mdm_location_tenant_isolation ON mdm.location USING (tenant_id = auth.current_tenant_id()) WITH CHECK (tenant_id = auth.current_tenant_id());
CREATE POLICY mdm_party_location_tenant_isolation ON mdm.party_location USING (tenant_id = auth.current_tenant_id()) WITH CHECK (tenant_id = auth.current_tenant_id());
CREATE POLICY mdm_party_relationship_tenant_isolation ON mdm.party_relationship USING (tenant_id = auth.current_tenant_id()) WITH CHECK (tenant_id = auth.current_tenant_id());
CREATE POLICY mdm_street_alias_tenant_isolation ON mdm.street_alias USING (tenant_id = auth.current_tenant_id());
