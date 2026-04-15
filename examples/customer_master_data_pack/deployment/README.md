# customer_master_data_pack/deployment

**Audience:** humans and AI agents  
**Last reviewed:** 2026-03-19

## Purpose
This folder contains the **deployment artifacts** for the `customer_master_data_pack` example package.

## What belongs here
bundle activation previews, promotion plans, and test-run summaries for the curated customer master-data bundle.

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
- `examples/customer_master_data_pack/README.md`
- `docs/agents/extension_playbook.md`
- `docs/architecture/core_composition_framework.md`
