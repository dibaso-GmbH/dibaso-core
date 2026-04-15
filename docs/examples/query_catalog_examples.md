# Query Catalog Examples

## Example 1: Lookup by party_id

```yaml
# query_specs/mdm_party.yaml
- query_key: "mdm.party/lookup"
  query_class: "lookup"
  table_fqn: "mdm.party"
  sql_template: "SELECT party_id, party_type, tenant_id FROM mdm.party WHERE tenant_id = $1 AND party_id = $2"
  param_spec:
    - { name: "tenant_id", type: "uuid" }
    - { name: "party_id", type: "uuid" }
  classification: "CONFIDENTIAL"
  visibility_scope: "TENANT_PUBLIC"
```

## Example 2: Phonetic person search

```yaml
- query_key: "mdm.person/search_phonetic"
  query_class: "lookup"
  table_fqn: "mdm.person"
  sql_template: >
    SELECT p.party_id, p.full_name_key, p.surname_norm, p.given_names_norm
    FROM mdm.person p
    WHERE p.tenant_id = $1
      AND (p.surname_cologne = $2 OR p.surname_dmetaphone = $3)
    ORDER BY p.full_name_key
    LIMIT 50
  param_spec:
    - { name: "tenant_id", type: "uuid" }
    - { name: "cologne_code", type: "text" }
    - { name: "dmetaphone_code", type: "text" }
  classification: "CONFIDENTIAL"
```

## Example 3: Extension-owned field query

When the `customer_notes_extension` is active, the catalog contains a `notes` column on `mdm.customer_profile_ext`. An extension query spec can reference it:

```yaml
- query_key: "mdm.customer_profile_ext/detail_with_notes"
  query_class: "detail"
  table_fqn: "mdm.customer_profile_ext"
  sql_template: "SELECT party_id, notes FROM mdm.customer_profile_ext WHERE tenant_id = $1 AND party_id = $2"
  param_spec:
    - { name: "tenant_id", type: "uuid" }
    - { name: "party_id", type: "uuid" }
  owner_kind: "extension"
  owner_id: "customer-notes"
  classification: "CONFIDENTIAL"
```

## Example 4: Relationship expansion (person → location)

```yaml
- query_key: "mdm.person/with_locations"
  query_class: "relationship_expansion"
  table_fqn: "mdm.person"
  sql_template: >
    SELECT p.party_id, p.full_name_key, l.street_line, l.postal_code, l.city
    FROM mdm.person p
    JOIN mdm.party_location pl ON pl.party_id = p.party_id AND pl.tenant_id = p.tenant_id
    JOIN mdm.location l ON l.location_id = pl.location_id AND l.tenant_id = pl.tenant_id
    WHERE p.tenant_id = $1 AND p.party_id = $2
  join_paths:
    - "person_to_party_location"
    - "party_location_to_location"
  classification: "CONFIDENTIAL"
```
