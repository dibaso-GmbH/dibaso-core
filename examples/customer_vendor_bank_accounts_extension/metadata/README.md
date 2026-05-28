# customer_vendor_bank_accounts_extension/metadata

**Audience:** humans and AI agents  
**Last reviewed:** 2026-05-28

## Purpose
This folder contains the **metadata artifacts** for the `customer_vendor_bank_accounts_extension` example package.

## What belongs here
metadata patch files, schema intent, view/security/test declarations, and generated extension descriptors.

## How to review changes
1. Read the parent extension/bundle README first.
2. Check whether sibling folders also need updates:
   - `metadata/`
   - `sql/`
   - `ui/`
   - `mcp/`
   - `tests/`
   - `deployment/`
   - `security/` (where present)
3. If behavior changes, update both the generated artifacts and the human/agent docs.

## Rules
- do not silently change security posture
- do not edit generated artifacts without updating the source prompt/spec/example context
- keep filenames, IDs, versions, and manifest references consistent

## Related docs
- `examples/customer_vendor_bank_accounts_extension/README.md`
- `docs/agents/extension_playbook.md`
- `docs/architecture/core_composition_framework.md`
