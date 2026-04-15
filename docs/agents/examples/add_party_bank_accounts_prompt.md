# Prompt Example — Add Customer and Vendor Bank Accounts Extension

Add a new master-data extension for customer and vendor bank accounts.

Requirements:
- Support multiple bank accounts per party.
- Store IBAN and SWIFT/BIC.
- Validate with local deterministic rules first.
- Integrate with an external IBAN validator service to enrich or verify the bank/account holder name if available.
- If the external service is unavailable, save the record but emit a warning.
- Support marking one account as the default.
- Support direct debit enablement and DACH/SEPA mandate details.
- Support links to payment providers such as PayPal, VISA/card processors, and Revolut.
- Add reconciliation master data needed later for matching bank or PSP statements with invoices.
- Add a Bank Accounts tab to customer and vendor cards.
- Keep this extension at master-data scope only.
- Generate metadata patches, Alembic migration, UI diffs, MCP tool diffs, tests, extension manifest, and a delivery pipeline plan.
- Assume the extension is security-sensitive and require HITL review for production promotion.
