# Bank Accounts Master Data Extension (Customer + Vendor)

This example demonstrates how dibaso-core can introduce a **new master-data aggregate** rather than just a new column.

It adds a reusable `party-bank-accounts` extension that models:

- normalized bank accounts
- party-to-bank-account links with role scope (`CUSTOMER`, `VENDOR`, `BOTH`)
- direct debit mandates
- payment provider links (PayPal, Revolut, card processors, etc.)
- reconciliation master data for future bank/PSP statement matching

## Why this is a strong validation of dibaso-core

The earlier examples (`notes`, `linkedin_profile_url`) are additive field extensions.
This example proves the framework can also add a **submodel aggregate** with:

- multiple new tables
- new UI tabs and nested grids
- new MCP tools
- new validation and security rules
- generated tests
- zero-downtime delivery planning

## Scope

Master data only. This example intentionally does **not** implement:

- payment posting
- statement import
- automatic reconciliation
- direct debit execution

Those belong in later workflow/action extensions.
