# Skill: Frontend i18n Pattern (UI shell)

**Scope:** Authoring user-facing text in the SvelteKit UI shell
(`apps/ui_shell`) and the shared UI packages (`packages/*`) so the
application is fully localised, snapshot-consistent, and free of
hardcoded strings.

## Core Rules

- **No hardcoded user-facing strings.** Never write literal labels,
  buttons, headings, tooltips, error text, or placeholders in `.svelte`
  components, routes, or `packages/*/src`. Every visible string goes
  through the `t()` translator with a namespaced key. The gate
  `scripts/check_no_hardcoded_strings.py` and the Playwright suite
  `apps/ui_shell/tests/e2e/i18n-coverage.spec.ts` fail on raw text.
- **Key namespacing is `owner.surface.element`.** Framework keys are
  owned by the framework catalog; each extension owns its own namespace
  (e.g. `customer.list.title`). Framework keys NEVER live in an
  extension catalog and vice versa.
- **Snapshot-scoped, owned bundles.** Active labels are delivered from
  `GET /v1/ui/labels/{locale}?scope=active`, which returns the merged
  framework + active-extension catalog plus a `snapshot_id` /
  `bundle_etag`. The `snapshot_id` is the tenant's resolved
  `effective_version` (see `dibaso_composition.snapshot_service` and
  `dibaso_ui_runtime.router.build_router(active_snapshot_resolver=...)`).
- **First-paint locale, no English flash.** The root `+layout.ts` (the app has no server render) reads the locale from the `dibaso_locale` cookie or `navigator.language`, sets `<html lang dir>` (including RTL) and loads the active label bundle before the first render. The first paint must already be in the request locale.
- **Translations live in both locales.** Whenever you add a key, add it
  to **both** `en` and `de` catalogs. Untranslated keys are not a silent
  fallback — they are observable (see telemetry below).

## Missing-key telemetry

- The frontend translator queues a cache-miss event
  (`#lib/i18n/missTelemetry.ts`, deduped per `locale+key`, flushed every
  5s / 20 events / on `pagehide`) and posts it to
  `POST /v1/ui/telemetry/i18n-miss` (rate-limited per IP →
  `UI_TELEMETRY_RATE_LIMITED`, 429).
- The backend records the Prometheus counter
  `dibaso_i18n_missing_key_total{owner,locale}` and writes an
  `audit.event_log` event `i18n.missing_key`, with `owner` resolved from
  the live UI ownership map.

## Pseudo-locale QA

- `en-XA` is a **derived** QA pseudo-locale, not a stored catalog.
  `pseudo_localize()` accents and expands the English base while
  preserving `{placeholders}`, exposing hardcoded strings, truncation,
  and broken interpolation. It is selectable in Settings.

## Verification (UI is a DOM bug)

- An i18n bug is a rendered-DOM bug. Confirm de-DE first paint contains
  the German label and **does not** contain the English one via a
  Playwright assertion — not by inspecting the API
  JSON alone. See
  [ui_rendering_verification.md](ui_rendering_verification.md).

## Related

- `docs/development/localisation.md` — "Frontend i18n (UI shell)"
  section.
- `apps/ui_shell/README.md` — i18n section.
- `.github/instructions/frontend-i18n.instructions.md` — "Frontend i18n (UI shell)" rules.
