# Customer & Vendor Bank Accounts Extension

**Audience:** humans and AI agents
**Last reviewed:** 2026-05-28

## Purpose

This extension adds a **master-data aggregate** for bank accounts to the Universal Party Model.

It supports:
- multiple bank accounts per party
- customer/vendor/both role scope
- default account flags
- direct debit mandates
- payment provider links
- reconciliation master data for future statement matching

## Security posture
- full IBAN is treated as finance-sensitive
- masked views by default
- hidden from partner portals
- optional external validation may enrich data but may never be required for successful save

## Delivery posture
- additive migration only
- standard suite + extension suite must pass
- default promotion policy: **HITL required** because of sensitive financial data


## Notes for contributors
- This is the largest master-data extension example in the public repo.
- Treat security posture, masking, portal visibility, and external validation behavior as first-class artifacts.
- Do not quietly widen visibility or auto-activation policy.

## Related docs
- `examples/customer_vendor_bank_accounts_extension/security/README.md`
- `examples/customer_vendor_bank_accounts_extension/deployment/README.md`
- `docs/agents/extension_playbook.md`
