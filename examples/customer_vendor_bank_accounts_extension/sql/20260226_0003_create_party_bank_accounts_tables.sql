-- Additive, zero-downtime friendly master-data extension
CREATE TABLE IF NOT EXISTS mdm.bank_account (
  tenant_id uuid NOT NULL,
  bank_account_id uuid NOT NULL,
  country_code char(2) NOT NULL,
  currency_code char(3) NULL,
  iban_normalized text NULL,
  iban_masked text NOT NULL,
  iban_hash char(64) NULL,
  iban_last4 char(4) NULL,
  swift_bic varchar(11) NULL,
  bank_name_input text NULL,
  bank_name_verified text NULL,
  account_holder_name_input text NULL,
  account_holder_name_verified text NULL,
  validation_status text NOT NULL DEFAULT 'PENDING',
  validation_source text NULL,
  validated_at timestamptz NULL,
  is_active boolean NOT NULL DEFAULT true,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, bank_account_id)
);
CREATE UNIQUE INDEX IF NOT EXISTS uq_bank_account_iban_hash ON mdm.bank_account (tenant_id, iban_hash) WHERE iban_hash IS NOT NULL;

CREATE TABLE IF NOT EXISTS mdm.party_bank_account (
  tenant_id uuid NOT NULL,
  party_bank_account_id uuid NOT NULL,
  party_id uuid NOT NULL,
  bank_account_id uuid NOT NULL,
  role_scope text NOT NULL,
  usage_type text NOT NULL,
  is_default boolean NOT NULL DEFAULT false,
  priority integer NOT NULL DEFAULT 100,
  active_from date NOT NULL DEFAULT current_date,
  active_to date NULL,
  display_label text NULL,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, party_bank_account_id)
);
CREATE UNIQUE INDEX IF NOT EXISTS uq_party_bank_account_default
  ON mdm.party_bank_account (tenant_id, party_id, role_scope, usage_type)
  WHERE is_default = true;

CREATE TABLE IF NOT EXISTS mdm.direct_debit_mandate (
  tenant_id uuid NOT NULL,
  mandate_id uuid NOT NULL,
  party_bank_account_id uuid NOT NULL,
  scheme text NOT NULL,
  mandate_reference text NOT NULL,
  creditor_identifier text NULL,
  signed_on date NULL,
  valid_from date NULL,
  valid_to date NULL,
  status text NOT NULL DEFAULT 'DRAFT',
  signed_artifact_id uuid NULL,
  last_used_on date NULL,
  notes text NULL,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, mandate_id)
);

CREATE TABLE IF NOT EXISTS mdm.payment_provider_link (
  tenant_id uuid NOT NULL,
  provider_link_id uuid NOT NULL,
  party_bank_account_id uuid NULL,
  provider text NOT NULL,
  provider_account_id text NULL,
  provider_customer_id text NULL,
  provider_payment_method_id text NULL,
  merchant_id text NULL,
  network_reference_mode text NULL,
  statement_source_type text NOT NULL DEFAULT 'PSP_API',
  is_active boolean NOT NULL DEFAULT true,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, provider_link_id)
);

CREATE TABLE IF NOT EXISTS mdm.bank_reconciliation_profile (
  tenant_id uuid NOT NULL,
  reconciliation_profile_id uuid NOT NULL,
  party_bank_account_id uuid NULL,
  provider_link_id uuid NULL,
  statement_format text NOT NULL,
  statement_account_reference text NULL,
  booking_text_patterns jsonb NULL,
  reference_fields_priority jsonb NOT NULL DEFAULT '[]'::jsonb,
  invoice_reference_mode text NOT NULL DEFAULT 'INVOICE_ID',
  auto_match_threshold numeric(6,3) NULL,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, reconciliation_profile_id)
);
