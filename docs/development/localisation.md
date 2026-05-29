# Localisation (i18n / L10n)

dibaso-core supports full locale-aware formatting for dates, numbers,
and currencies, translated error messages, and key-based runtime UI
labels.

## Locale codes

A **locale code** follows [BCP 47](https://www.rfc-editor.org/info/bcp47)
conventions: `<language>-<REGION>`.

| Code    | Language | Region  | Date format  | Decimal | Currency |
| ------- | -------- | ------- | ------------ | ------- | -------- |
| `en-US` | English  | US      | MM/DD/YYYY   | `.`     | $…       |
| `de-DE` | German   | Germany | DD.MM.YYYY   | `,`     | … €      |

`en-US` is the default.  Additional locales can be registered at
runtime via `register_locale()`.

## How locale is determined

1. **`X-Locale` header** — explicit locale override (highest priority).
2. **`Accept-Language` header** — standard browser header, parsed and
   matched against supported locales.
3. **Default** — `en-US` when no header is provided.

The resolved locale is stored in `SecurityContext.locale` and available
to all downstream handlers.

## Error messages

Error message translation files live in:

```
libs/dibaso_common/src/dibaso_common/error_messages/
├── en.json   # English (default)
└── de.json   # German
```

The resolver supports a **fallback chain**: `de-DE` → `de` → `en`.
If a message is missing in the target language, English is used.

```python
from dibaso_common.error_messages import resolve_message

resolve_message("DB_NOT_READY")                # English (default)
resolve_message("DB_NOT_READY", locale="de")   # German
resolve_message("DB_NOT_READY", locale="de-DE") # de-DE → de.json
```

Framework-owned and cross-extension error messages live in the base
catalogs above. Extension/domain packages may contribute removable
runtime error messages at startup:

```python
from dibaso_common.error_messages import register_messages

register_messages(
   owner="my_extension",
   locale="en",
   messages={"MY_EXTENSION_RULE_FAILED": "The rule failed."},
)
```

Duplicate codes with different templates raise `ValueError` during
startup. During compatibility migrations, an extension may register the
same code/template as the base catalog, but new removable extension
messages should not be added to the shared base catalog.

## Runtime UI labels

Runtime UI labels live in `dibaso_common.ui_messages`. The base catalog
is for framework-owned labels such as generic delete dialog chrome.
Extension/domain packages contribute entity titles, field labels, tabs,
sections, and action labels at startup:

```python
from dibaso_common.ui_messages import register_catalog, resolve

register_catalog(
   owner="my_extension",
   locale="de",
   messages={"entity.myentity.title": "Meine Entität"},
)

resolve("entity.myentity.title", "de-DE")  # falls back de-DE -> de -> en
```

Recommended package layout:

```text
my_extension/i18n/ui/en.json
my_extension/i18n/ui/de.json
my_extension/i18n/errors/en.json
my_extension/i18n/errors/de.json
```

## Formatting utilities

```python
from datetime import date
from decimal import Decimal
from dibaso_common.locale.formatters import (
    format_date,
    format_number,
    format_currency,
)

# Dates
format_date(date(2025, 6, 28), "en-US")  # "06/28/2025"
format_date(date(2025, 6, 28), "de-DE")  # "28.06.2025"

# Numbers
format_number(1234567, "en-US")           # "1,234,567"
format_number(1234567, "de-DE")           # "1.234.567"
format_number(Decimal("9999.99"), "de-DE") # "9.999,99"

# Currency
format_currency(1234.50, "en-US")         # "$1,234.50"
format_currency(1234.50, "de-DE")         # "1.234,50 €"
```

## Adding a new locale

1. Create a `LocaleConfig` instance with the region's formatting rules.
2. Call `register_locale(config)` at startup, or add it to the built-in
   registry in `libs/dibaso_common/src/dibaso_common/locale/__init__.py`.
3. Create a `<lang>.json` file in `error_messages/` with translated
   framework error messages (copy `en.json` as a template).
4. Add corresponding framework UI labels in `ui_messages/<lang>.json`
   when the new locale is supported for runtime UI text.
5. Add tests in `tests/unit/test_locale_config.py` and
   `tests/unit/test_locale_formatters.py`.

## Adding a new error message

When adding a new error code:

1. Decide whether the code is framework-owned or extension-owned.
2. For framework-owned codes, add the English message to
   `error_messages/en.json`.
3. Add the German translation to `error_messages/de.json`.
4. For extension-owned codes, register the extension catalogs at startup
   instead of adding removable text to the base catalog.
5. Use `{placeholder}` syntax for dynamic values.

## Frontend i18n (UI shell)

The SvelteKit UI shell renders the user's locale at first paint with no English
flash, and surfaces missing translations as a production signal:

- **First-paint locale.** `+layout.server.ts` fetches the active label bundle
  (`/v1/ui/labels/{locale}?scope=active`) by cookie/`Accept-Language`, and
  `hooks.server.ts` stamps `<html lang dir>` (including RTL) before hydration.
- **Active-snapshot bundle.** `scope=active` returns the full merged catalog
  (framework + every activated extension) plus a `snapshot_id` / `bundle_etag`
  and an `X-Dibaso-Snapshot` header. When a per-tenant snapshot resolver is
  wired (`build_router(active_snapshot_resolver=...)`), the `snapshot_id` is the
  tenant's resolved `effective_version`; see
  [extension-authoring.md](extension-authoring.md).
- **Missing-key telemetry.** The frontend translator queues a cache-miss event
  (`$lib/i18n/missTelemetry.ts`) and flushes it to
  `POST /v1/ui/telemetry/i18n-miss` (rate-limited per IP). The backend records
  the `dibaso_i18n_missing_key_total{owner,locale}` Prometheus counter and an
  `i18n.missing_key` audit event, so untranslated keys are observable.
- **Pseudo-locale QA.** `en-XA` is a derived QA pseudo-locale (not a stored
  catalog): `pseudo_localize()` accents and expands the English base while
  preserving `{placeholders}`, exposing hardcoded strings, truncation, and
  broken interpolation. It is selectable in Settings.
- **No hardcoded strings.** `scripts/check_no_hardcoded_strings.py` scans the
  routes / `lib/ui` / `lib/components` / packages for raw user-facing text, and
  `apps/ui_shell/tests/e2e/i18n-coverage.spec.ts` asserts no raw-key leaks per
  surface in `en-US` and `de-DE`.
