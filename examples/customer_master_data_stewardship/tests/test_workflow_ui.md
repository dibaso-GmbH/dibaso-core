# Customer Master Data Stewardship — UI Test Steps

> **Audience:** Human testers, QA | **Last reviewed:** 2026-03-24

These are manual test steps for verifying the flagship workflow through the browser UI.

## Prerequisites

- Stack running via `./scripts/dev_fast_up.sh`
- Demo database seeded (automatic from initdb scripts)
- Browser open at `https://app.dibaso.test` (or `http://localhost:4173`)

---

## Test 1: Customer list rendering

1. Open the UI shell.
2. Navigate to the customer list via the omnibar or sidebar.
3. **Verify:** The list renders with columns derived from backend metadata.
4. **Verify:** The list shows at least the seed contacts (if seed data was loaded).

## Test 2: Customer card view

1. Click on a customer record in the list.
2. **Verify:** The card view renders with sections, tabs, and fields from metadata.
3. **Verify:** Extension fields are visible (e.g., notes, LinkedIn profile URL).
4. **Verify:** Request correlation ID is visible in the browser dev console network tab.

## Test 3: Clean create via UI

1. Use the "New Contact" action or omnibar.
2. Enter: `Rainer Meyer, Rhonestrasse 14, 1204 Genf, CH`
3. **Verify:** Response shows `CREATED_NEW_PARTY_NEW_LOCATION`.
4. **Verify:** The new contact appears in the customer list.

## Test 4: Duplicate detection (HITL)

1. With contact from Test 3 existing, create a new contact:
   `Reiner Meier, Bahnhofstrasse 1, 8001 Zurich, CH`
2. **Verify:** The UI shows a duplicate-review prompt.
3. **Verify:** Options include "Create new", "Merge", or "Cancel".
4. Choose "Create new".
5. **Verify:** The new contact is created.
6. **Verify:** The HITL request is resolved.

## Test 5: Address collision

1. Create contact: `Acme Corp, Rue du Rhône 14, 1204 Genève, CH`
2. **Verify:** Response shows `CREATED_NEW_PARTY_LINKED_EXISTING_LOCATION`.
3. **Verify:** The location is reused from Test 3.

## Test 6: Existing match

1. Create contact: `Rainer Meier, Rue du Rhône 14, 1204 Genève, CH`
2. **Verify:** Response shows `EXISTING_MATCH_FOUND`.
3. **Verify:** No new party created.

## Test 7: Evidence and observability

1. Open browser dev tools → Network tab.
2. Perform any contact creation.
3. **Verify:** Response headers include `x-request-id`.
4. **Verify:** Response headers include `x-dibaso-trace-id` (if tracing enabled).
5. Open Grafana at `http://localhost:3000`.
6. **Verify:** HTTP request metrics show the request.

---

## Pass criteria

All 7 tests pass when:
- UI renders metadata-driven views correctly
- All 4 outcome paths are exercised
- HITL review flow completes
- Request correlation is visible
- No console errors in the browser
