# SQL Inventory

Generated as part of W7b-pre (vNext execution plan).

## Summary

| Category | Count | Action |
|----------|-------|--------|
| READ (SELECT) | 22 | Convert to catalog-backed reads |
| WRITE (INSERT/UPDATE/DELETE) | 16 | Keep as explicit service code |
| **Total** | **38** | |

## READ SQL strings (catalog conversion targets)

| File | Line | Function | SQL Summary | Catalog Key |
|------|------|----------|-------------|-------------|
| master_data.py | ~140 | search_phonetic | SELECT party_id, full_name_key FROM mdm.person WHERE phonetic | mdm.person/search_phonetic |
| master_data.py | ~175 | search_phonetic_extended | SELECT party_id, full_name_key, surname_norm FROM mdm.person | mdm.person/search_phonetic_extended |
| master_data.py | ~276 | find_location_by_hash | SELECT location_id FROM mdm.location WHERE address_hash | mdm.location/lookup_by_hash |
| master_data.py | ~336 | find_location_by_hash (dup) | SELECT location_id FROM mdm.location WHERE address_hash | mdm.location/lookup_by_hash |
| mcp_server/main.py | ~76 | check_inventory_levels | SELECT warehouse_id, SUM(quantity) | core.inventory_ledger/check_levels |
| mcp_server/main.py | ~94 | unpaid_invoices | SELECT invoice_id, customer_id | core.invoice/unpaid_report |
| mcp_server/main.py | ~136 | search_customers | SELECT p.party_id, pe.first_name FROM mdm.person | mdm.person/search_phonetic |
| mcp_server/main.py | ~205 | find_location | SELECT location_id FROM mdm.location | mdm.location/lookup_by_hash |
| mcp_server/main.py | ~209 | find_person | SELECT party_id FROM mdm.person | mdm.person/lookup_by_name_key |
| mcp_server/main.py | ~319 | hitl_status | SELECT payload, status FROM workflow.hitl_request | workflow.hitl_request/lookup_by_response_id |
| master_data_chat.py | ~221 | check_hitl | SELECT status, payload FROM workflow.hitl_request | workflow.hitl_request/lookup_by_response_id |
| master_data_chat.py | ~328 | list_hitl | SELECT response_id, status, payload | workflow.hitl_request/list_pending |
| ui_customer_views.py | ~59 | get_columns | SELECT column_name (metadata) | metadata introspection |
| ui_customer_views.py | ~227 | location_detail | SELECT l.street_line, l.postal_code | mdm.location/detail |
| ui_customer_views.py | ~363 | customer_count | SELECT COUNT(*) | mdm.person/count |
| ui_customer_views.py | ~371 | customer_list | SELECT customer_list_columns | mdm.person/list |
| ui_customer_views.py | ~422 | view_preference | SELECT payload | ui.user_view_preference/lookup |
| ui_customer_views.py | ~500 | customer_detail | SELECT cols | mdm.person/detail |
| ui_customer_views.py | ~506 | location_for_detail | SELECT l.street_line | mdm.location/detail |
| ui_customer_views.py | ~529 | name_lookup | SELECT p.party_id, full_name | mdm.person/search_name |
| ui_action_flows.py | ~93 | job_status | SELECT job_id, report_key, status | workflow.report_job/list_for_request |
| core_api/main.py | ~122 | inventory_check | SELECT warehouse_id, SUM(quantity) | core.inventory_ledger/check_levels |
| core_api/main.py | ~148 | unpaid_invoices | SELECT invoice_id, customer_id | core.invoice/unpaid_report |

## WRITE SQL strings (not catalog-managed)

| File | Line | Operation | SQL Summary |
|------|------|-----------|-------------|
| master_data.py | ~343 | INSERT | INSERT INTO mdm.party |
| master_data.py | ~350 | INSERT | INSERT INTO mdm.person |
| master_data.py | ~379 | INSERT | INSERT INTO mdm.location |
| master_data.py | ~397 | INSERT | INSERT INTO mdm.party_location |
| mcp_server/main.py | ~272 | INSERT | INSERT INTO workflow.hitl_request |
| mcp_server/main.py | ~329 | UPDATE | UPDATE workflow.hitl_request SET status=REJECTED |
| mcp_server/main.py | ~347 | UPDATE | UPDATE workflow.hitl_request SET status=APPROVED |
| master_data_chat.py | ~152 | INSERT | INSERT INTO workflow.hitl_request |
| ui_customer_views.py | ~451 | INSERT | INSERT INTO ui.user_view_preference (upsert) |
| ui_action_flows.py | ~53 | INSERT | INSERT INTO workflow.hitl_request |
| ui_action_flows.py | ~74 | INSERT | INSERT INTO workflow.report_job |
| push_api.py | ~101 | INSERT | INSERT INTO platform.push_subscription (upsert) |
| push_api.py | ~173 | DELETE | DELETE FROM platform.push_subscription |
| push_api.py | ~253 | DELETE | DELETE FROM platform.push_subscription |
| audit.py | ~35 | INSERT | INSERT INTO audit.event_log |
| ui_action_flows.py | ~109 | UPDATE | UPDATE workflow.hitl_request (approve) |
