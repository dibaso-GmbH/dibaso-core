# Customer Notes Extension Example

**Audience:** humans and AI agents
**Last reviewed:** 2026-05-28

## Purpose

This example shows how **dibaso-core** handles a natural-language schema change request safely:

> Add a new internal free-text field `notes` to customers so users can store operational hints like
> “Remember to ask them about the shipping ramp before delivery.”

The example demonstrates five generated artifacts:

1. metadata patches
2. SQL migration
3. UI schema diff
4. MCP tool diff
5. generated test plan

It also demonstrates the **extension planner** used to make multiple extensions concur without overwriting each other:
- extensions are merged using a dependency graph
- `before` / `after` edges and explicit dependencies establish order
- conflicts are detected by scanning field definitions, tool schema changes, and UI control keys
- if several extensions target the same UI anchor, a deterministic order is computed
- user overrides can add explicit precedence rules

This is inspired by the **extension object** and **dependency** model in Microsoft Dynamics 365 Business Central, where extensions add fields/pages/actions without code-customizing the base app, and app dependencies are declared explicitly in `app.json`. The key difference is that dibaso makes the execution order deterministic and reviewable, because Business Central event/codeunit order is not guaranteed in all cases.


## Alembic migration

The same change is also represented as a real Alembic revision in:

- `apps/core_api/alembic/versions/20260226_0001_add_notes_to_customer_profile_ext.py`

This shows how prompt-driven metadata changes map to a service-owned migration stream.

It also includes a generated **delivery pipeline** showing how the standard framework regression suite and the extension-specific suite are run in an isolated preview environment before additive online promotion.

## Related docs
- `docs/agents/extension_playbook.md`
- `examples/customer_notes_extension/metadata/README.md`
- `examples/customer_notes_extension/ui/README.md`
