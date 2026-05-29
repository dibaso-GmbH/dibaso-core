-- Demo seed for the party-bank-accounts extension (plan 162 R3).
--
-- Encapsulated inside the extension capsule. Applied AFTER schema migrations
-- (the bank tables are created by Alembic, post-initdb) by the demo seed
-- runner (core_api.seed_demo), gated by DIBASO_DEMO_SEED. Idempotent via
-- ON CONFLICT DO NOTHING so re-running is safe.
--
-- Seeds bank accounts for two existing demo customers so the merged
-- "Bankkonten" tab renders real rows in the fully functional environment:
--   p2 = Jean-Luc Meier (CH), p3 = Sophie Dubois (FR)

DO $$
DECLARE
  demo_tenant uuid := '00000000-0000-0000-0000-000000000001';
  p2  uuid := '10000000-0000-0000-0000-000000000002';
  p3  uuid := '10000000-0000-0000-0000-000000000003';
  ba2 uuid := '30000000-0000-0000-0000-000000000002';
  ba3 uuid := '30000000-0000-0000-0000-000000000003';
  pba2 uuid := '40000000-0000-0000-0000-000000000002';
  pba3 uuid := '40000000-0000-0000-0000-000000000003';
  mnd3 uuid := '50000000-0000-0000-0000-000000000003';
BEGIN
  -- Only seed if the extension's tables exist.
  IF to_regclass('mdm.party_bank_account') IS NULL THEN
    RETURN;
  END IF;

  INSERT INTO mdm.bank_account(
    tenant_id, bank_account_id, country_code, currency_code,
    iban_masked, iban_last4, swift_bic, bank_name_input,
    account_holder_name_input, validation_status)
  VALUES
    (demo_tenant, ba2, 'CH', 'CHF',
     'CH** **** **** **** *45 6', '0456', 'UBSWCHZH80A', 'UBS Switzerland AG',
     'Jean-Luc Meier', 'VERIFIED'),
    (demo_tenant, ba3, 'FR', 'EUR',
     'FR** **** **** **** **** *78 9', '7890', 'BNPAFRPP', 'BNP Paribas',
     'Sophie Dubois', 'VERIFIED')
  ON CONFLICT DO NOTHING;

  INSERT INTO mdm.party_bank_account(
    tenant_id, party_bank_account_id, party_id, bank_account_id,
    role_scope, usage_type, is_default, priority, display_label)
  VALUES
    (demo_tenant, pba2, p2, ba2, 'CUSTOMER', 'COLLECTION', true, 10, 'Primary (UBS)'),
    (demo_tenant, pba3, p3, ba3, 'CUSTOMER', 'COLLECTION', true, 10, 'Primary (BNP)')
  ON CONFLICT DO NOTHING;

  INSERT INTO mdm.direct_debit_mandate(
    tenant_id, mandate_id, party_bank_account_id, scheme,
    mandate_reference, creditor_identifier, signed_on, status)
  VALUES
    (demo_tenant, mnd3, pba3, 'SEPA_CORE',
     'MND-2026-0003', 'FR00ZZZ123456', current_date - 30, 'ACTIVE')
  ON CONFLICT DO NOTHING;
END $$;
