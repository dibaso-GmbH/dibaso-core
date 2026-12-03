---
applyTo: "apps/ui_shell/**,packages/**,libs/dibaso_common/src/dibaso_common/ui_messages/**"
---
# Frontend i18n (UI shell)

- No hardcoded user-facing strings in Svelte components, routes or `packages/*`: every label/message goes through the `t()` translator with a namespaced key (`owner.surface.element`). `scripts/check_no_hardcoded_strings.py` and `apps/ui_shell/tests/e2e/i18n-coverage.spec.ts` fail on raw text.
- Keys are **owned**: framework keys never live in extension catalogs and vice versa. Active label bundles are snapshot-scoped, served by `/v1/ui/labels/{locale}?scope=active`.
- The first server-rendered paint is already in the request locale (no English flash): set `<html lang dir>` in `hooks.server.ts`.
- Framework labels: `libs/dibaso_common/src/dibaso_common/ui_messages/{en,de}.json`; add every key to **both**.
- More: [docs/agents/skills/frontend_i18n_pattern.md](../../docs/agents/skills/frontend_i18n_pattern.md), "Frontend i18n (UI shell)" in `docs/development/localisation.md`.
