-- 91_demo_seed_more_customers.sql
-- Adds 3 more demo customers (CUST-1002..1004) so dev-fast always
-- starts with at least 5 customers in the demo tenant.
-- Idempotent: ON CONFLICT DO NOTHING.

DO $$
DECLARE
  demo_tenant uuid := '00000000-0000-0000-0000-000000000001';
  p3   uuid := '10000000-0000-0000-0000-000000000003';
  p4   uuid := '10000000-0000-0000-0000-000000000004';
  p5   uuid := '10000000-0000-0000-0000-000000000005';
  loc3 uuid := '20000000-0000-0000-0000-000000000003';
  loc4 uuid := '20000000-0000-0000-0000-000000000004';
  loc5 uuid := '20000000-0000-0000-0000-000000000005';
BEGIN
  INSERT INTO mdm.party(tenant_id, party_id, party_type)
  VALUES
    (demo_tenant, p3, 'PERSON'),
    (demo_tenant, p4, 'PERSON'),
    (demo_tenant, p5, 'PERSON')
  ON CONFLICT DO NOTHING;

  INSERT INTO mdm.person(tenant_id, party_id, first_name, last_name, full_name_key, phonetic_tokens,
    surname_norm, given_names_norm, given_name_tokens, surname_cologne, title)
  VALUES
    (demo_tenant, p3, 'Sophie',  'Dubois',     'SOPHIE|DUBOIS',
     ARRAY['SOPHIE|DUBOIS','LN:DUBOIS','FN:SOPHIE','CLN:318'],
     'DUBOIS',     'SOPHIE',
     '[{"token":"SOPHIE","is_initial":false}]'::jsonb,
     '318', NULL),
    (demo_tenant, p4, 'Marco',   'Rossi',      'MARCO|ROSSI',
     ARRAY['MARCO|ROSSI','LN:ROSSI','FN:MARCO','CLN:78'],
     'ROSSI',      'MARCO',
     '[{"token":"MARCO","is_initial":false}]'::jsonb,
     '78',  NULL),
    (demo_tenant, p5, 'Anna',    'Schmidt',    'ANNA|SCHMIDT',
     ARRAY['ANNA|SCHMIDT','LN:SCHMIDT','FN:ANNA','CLN:868'],
     'SCHMIDT',    'ANNA',
     '[{"token":"ANNA","is_initial":false}]'::jsonb,
     '868', NULL)
  ON CONFLICT DO NOTHING;

  INSERT INTO mdm.party_role(tenant_id, party_id, role_code)
  VALUES
    (demo_tenant, p3, 'CUSTOMER'),
    (demo_tenant, p4, 'CUSTOMER'),
    (demo_tenant, p5, 'CUSTOMER')
  ON CONFLICT DO NOTHING;

  INSERT INTO mdm.location(tenant_id, location_id, country_code, postal_code, city, street_line, normalized_json, address_hash)
  VALUES
    (demo_tenant, loc3, 'FR', '75008', 'PARIS',  'AVENUE DES CHAMPS-ELYSEES 22',
     '{"country_code":"FR","postal_code":"75008","city":"PARIS","street_line":"AVENUE DES CHAMPS-ELYSEES 22"}'::jsonb,
     'addr_hash_demo_3'),
    (demo_tenant, loc4, 'IT', '20121', 'MILANO', 'VIA MONTENAPOLEONE 8',
     '{"country_code":"IT","postal_code":"20121","city":"MILANO","street_line":"VIA MONTENAPOLEONE 8"}'::jsonb,
     'addr_hash_demo_4'),
    (demo_tenant, loc5, 'DE', '10115', 'BERLIN', 'FRIEDRICHSTRASSE 100',
     '{"country_code":"DE","postal_code":"10115","city":"BERLIN","street_line":"FRIEDRICHSTRASSE 100"}'::jsonb,
     'addr_hash_demo_5')
  ON CONFLICT DO NOTHING;

  INSERT INTO mdm.party_location(tenant_id, party_id, location_id)
  VALUES
    (demo_tenant, p3, loc3),
    (demo_tenant, p4, loc4),
    (demo_tenant, p5, loc5)
  ON CONFLICT DO NOTHING;

  INSERT INTO mdm.customer_profile_ext(tenant_id, party_id, customer_no, delivery_instructions)
  VALUES
    (demo_tenant, p3, 'CUST-1002', 'Leave parcels with concierge'),
    (demo_tenant, p4, 'CUST-1003', 'Loading bay open 09:00-17:00'),
    (demo_tenant, p5, 'CUST-1004', 'Side entrance preferred')
  ON CONFLICT DO NOTHING;
END $$;
