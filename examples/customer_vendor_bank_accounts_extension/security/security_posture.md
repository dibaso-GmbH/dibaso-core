# Security Posture — Bank Accounts Extension

This extension handles **sensitive financial master data**.

## Mandatory controls
- Full IBAN is never shown by default outside finance/treasury roles.
- Masked IBAN is the default display value.
- Partner portals must not receive bank-account data.
- External validation providers are optional and must never become a hard dependency for saves.
- Validation and enrichment results must be auditable.
- Sensitive fields should be encrypted or otherwise protected in the private ERP implementation.

## Recommended display rules
- Internal finance users: full view
- General internal users: masked view
- Customer portal: hidden
- Vendor portal: hidden
- Group reports: masked unless explicitly elevated
