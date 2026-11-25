---
applyTo: "apps/ui_shell/**,packages/**,libs/dibaso_common/src/dibaso_common/ui_messages/**"
---
# Frontend i18n (UI shell)

- **Never** hardcode user-facing strings in Svelte components, routes, or `packages/*`. Every label/message must come through the `t()` translator with a namespaced key (`owner.surface.element`). The gate `scripts/check_no_hardcoded_strings.py` and `apps/ui_shell/tests/e2e/i18n-coverage.spec.ts` will fail on raw text.
- Extension keys are **owned**: framework keys never live in extension catalogs and vice versa. Active label bundles are snapshot-scoped and delivered via `/v1/ui/labels/{locale}?scope=active`.
- The first server-rendered paint must already be in the request locale (no English flash). Set `<html lang dir>` in `hooks.server.ts`.
- Framework UI labels live in `libs/dibaso_common/src/dibaso_common/ui_messages/{en,de}.json`; add every key to **both**.
- See the skill [docs/agents/skills/frontend_i18n_pattern.md](../../docs/agents/skills/frontend_i18n_pattern.md) and the "Frontend i18n (UI shell)" section of `docs/development/localisation.md`.
