-- 90_demo_seed.sql
-- Seed demo tenant and some demo data.
-- Tenant id is hard-coded for deterministic local dev.

DO $$
DECLARE
  demo_tenant uuid := '00000000-0000-0000-0000-000000000001';
BEGIN
  INSERT INTO platform.tenant(tenant_id, tenant_group_id, name)
  VALUES (demo_tenant, NULL, 'Demo Tenant')
  ON CONFLICT DO NOTHING;

  INSERT INTO core.items(tenant_id, item_id, sku, description, uom)
  VALUES
    (demo_tenant, 'ITEM-0001', 'SKU-0001', 'Demo Item 1', 'EA'),
    (demo_tenant, 'ITEM-0002', 'SKU-0002', 'Demo Item 2', 'EA')
  ON CONFLICT DO NOTHING;

  INSERT INTO core.inventory_ledger(tenant_id, item_id, warehouse_id, quantity, posting_ts)
  VALUES
    (demo_tenant, 'ITEM-0001', 'WH-A', 100, now() - interval '2 days'),
    (demo_tenant, 'ITEM-0001', 'WH-B', 25,  now() - interval '1 day'),
    (demo_tenant, 'ITEM-0002', 'WH-A', 50,  now() - interval '3 days')
  ON CONFLICT DO NOTHING;

  INSERT INTO core.unpaid_invoices(tenant_id, invoice_id, customer_id, due_date, amount, currency, status)
  VALUES
    (demo_tenant, 'INV-1000', 'CUST-01', current_date + 10, 1200.00, 'EUR', 'OPEN'),
    (demo_tenant, 'INV-1001', 'CUST-02', current_date - 5,  300.00,  'EUR', 'OVERDUE')
  ON CONFLICT DO NOTHING;
END $$;

DO $$
DECLARE
  demo_tenant uuid := '00000000-0000-0000-0000-000000000001';
  demo_user uuid := '00000000-0000-0000-0000-000000000010';
  p1 uuid := '10000000-0000-0000-0000-000000000001';
  p2 uuid := '10000000-0000-0000-0000-000000000002';
  loc1 uuid := '20000000-0000-0000-0000-000000000001';
  loc2 uuid := '20000000-0000-0000-0000-000000000002';
BEGIN
  INSERT INTO mdm.party(tenant_id, party_id, party_type)
  VALUES
    (demo_tenant, p1, 'PERSON'),
    (demo_tenant, p2, 'PERSON')
  ON CONFLICT DO NOTHING;

  INSERT INTO mdm.person(tenant_id, party_id, first_name, last_name, full_name_key, phonetic_tokens,
    surname_norm, given_names_norm, given_name_tokens, surname_cologne, title)
  VALUES
    (demo_tenant, p1, 'Rainer', 'Meyer', 'RAINER|MEYER',
     ARRAY['RAINER|MEYER','LN:MEYER','FN:RAINER','CLN:67'],
     'MEYER', 'RAINER',
     '[{"token":"RAINER","is_initial":false}]'::jsonb,
     '67', NULL),
    (demo_tenant, p2, 'Jean-Luc', 'Meier', 'JEANLUC|MEIER',
     ARRAY['JEANLUC|MEIER','LN:MEIER','FN:JEANLUC','CLN:67'],
     'MEIER', 'JEAN LUC',
     '[{"token":"JEAN","is_initial":false},{"token":"LUC","is_initial":false}]'::jsonb,
     '67', NULL)
  ON CONFLICT DO NOTHING;

  INSERT INTO mdm.party_role(tenant_id, party_id, role_code)
  VALUES
    (demo_tenant, p1, 'CUSTOMER'),
    (demo_tenant, p2, 'CUSTOMER')
  ON CONFLICT DO NOTHING;

  INSERT INTO mdm.location(tenant_id, location_id, country_code, postal_code, city, street_line, normalized_json, address_hash)
  VALUES
    (demo_tenant, loc1, 'CH', '1204', 'GENEVE', 'RHONESTRASSE 14', '{"country_code":"CH","postal_code":"1204","city":"GENEVE","street_line":"RHONESTRASSE 14"}'::jsonb, 'addr_hash_demo_1'),
    (demo_tenant, loc2, 'CH', '1201', 'GENEVE', 'RUE DE LAUSANNE 15', '{"country_code":"CH","postal_code":"1201","city":"GENEVE","street_line":"RUE DE LAUSANNE 15"}'::jsonb, 'addr_hash_demo_2')
  ON CONFLICT DO NOTHING;

  INSERT INTO mdm.party_location(tenant_id, party_id, location_id)
  VALUES
    (demo_tenant, p1, loc1),
    (demo_tenant, p2, loc2)
  ON CONFLICT DO NOTHING;

  INSERT INTO mdm.customer_profile_ext(tenant_id, party_id, customer_no, delivery_instructions)
  VALUES
    (demo_tenant, p1, 'CUST-1000', 'Ask for shipping ramp before delivery'),
    (demo_tenant, p2, 'CUST-1001', 'Deliver to front reception')
  ON CONFLICT DO NOTHING;

  -- optional extension columns may already exist if migrations/initdb added them
  BEGIN
    EXECUTE format('UPDATE mdm.customer_profile_ext SET notes = %L WHERE tenant_id = %L::uuid AND party_id = %L::uuid',
      'Remember to ask them about the shipping ramp before delivery',
      demo_tenant, p1);
  EXCEPTION WHEN undefined_column THEN
    NULL;
  END;

  BEGIN
    EXECUTE format('UPDATE mdm.customer_profile_ext SET linkedin_profile_url = %L WHERE tenant_id = %L::uuid AND party_id = %L::uuid',
      'https://www.linkedin.com/in/rainer-meyer',
      demo_tenant, p1);
  EXCEPTION WHEN undefined_column THEN
    NULL;
  END;

  INSERT INTO ui.role_profile(tenant_id, role_key, entity_key, view_key, payload)
  VALUES (
    demo_tenant,
    'tenant_user',
    'customer',
    'default',
    '{
      "roleKey":"tenant_user",
      "entity":"customer",
      "viewKey":"default",
      "defaultVisibleColumns":["customer_no","full_name","city","country_code","delivery_instructions"],
      "defaultExpandedSections":["contact_information","delivery_logistics"]
    }'::jsonb
  )
  ON CONFLICT DO NOTHING;
END $$;
