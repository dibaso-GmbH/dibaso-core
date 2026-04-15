# Localisation (i18n / L10n)

dibaso-core supports full locale-aware formatting for dates, numbers,
and currencies, as well as translated error messages.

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
   error messages (copy `en.json` as a template).
4. Add tests in `tests/unit/test_locale_config.py` and
   `tests/unit/test_locale_formatters.py`.

## Adding a new error message

When adding a new error code:

1. Add the English message to `error_messages/en.json`.
2. Add the German translation to `error_messages/de.json`.
3. Use `{placeholder}` syntax for dynamic values.
