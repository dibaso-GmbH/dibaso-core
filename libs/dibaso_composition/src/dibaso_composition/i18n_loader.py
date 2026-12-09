"""Manifest-driven extension i18n loader (plan 160 E2).

An extension declares its UI labels and AppError messages as locale JSON
files under ``artifacts.i18n``::

    "artifacts": {
      "i18n": {
        "ui":     {"en": "i18n/ui.en.json",     "de": "i18n/ui.de.json"},
        "errors": {"en": "i18n/errors.en.json",  "de": "i18n/errors.de.json"}
      }
    }

On activation the loader:

* loads every declared locale file (relative to the package root),
* verifies **locale parity** — the same key-set must exist for every locale
  (``EXT_I18N_PARITY``),
* verifies **placeholder parity** — ``{name}`` placeholders must match across
  locales for a key (``EXT_I18N_PLACEHOLDER``),
* enforces the extension **namespace** prefix per ownership rules
  (``EXT_I18N_NAMESPACE`` via ``assert_extension_*`` → ``EXT_FORBIDDEN_PREFIX``;
  declared ``namespace`` mismatch raises ``EXT_I18N_NAMESPACE``),
* registers catalogs through :mod:`dibaso_common.ui_messages` /
  :mod:`dibaso_common.error_messages`, whose ownership ledger raises on a
  cross-extension collision (mapped to ``EXT_I18N_COLLISION``).

Deactivation removes the owner's keys from the merged bundle.
"""

from __future__ import annotations

import json
import string
from pathlib import Path

from dibaso_common import error_messages, ui_messages
from dibaso_common.errors import AppError

from .models import ExtensionPackage

_REQUIRED_LOCALES = ("en", "de")


def _placeholders(template: str) -> frozenset[str]:
    return frozenset(name for _, name, _, _ in string.Formatter().parse(template) if name)


def _register(catalog, register, owner: str, locale: str, messages: dict[str, str]) -> None:
    try:
        register(owner=owner, locale=locale, messages=messages)
    except ValueError as exc:
        key, other = next(
            (k, o) for k in messages if (o := catalog.owner_of(k, locale)) not in (owner, "unknown")
        )
        raise AppError(
            "EXT_I18N_COLLISION",
            meta={"owner": owner, "artifact_key": key, "conflicts_with": other},
        ) from exc


def _load_locale_files(
    root: Path, owner: str, mapping: dict[str, str]
) -> dict[str, dict[str, str]]:
    out: dict[str, dict[str, str]] = {}
    for locale, rel in mapping.items():
        path = (root / rel).resolve()
        if not path.exists():
            raise AppError(
                "EXT_I18N_PARITY",
                meta={"owner": owner, "locale": locale, "detail": f"missing i18n file {rel}"},
            )
        out[locale] = json.loads(path.read_text(encoding="utf-8"))
    return out


def _assert_locale_parity(owner: str, kind: str, by_locale: dict[str, dict[str, str]]) -> None:
    for required in _REQUIRED_LOCALES:
        if required not in by_locale:
            raise AppError(
                "EXT_I18N_PARITY",
                meta={
                    "owner": owner,
                    "locale": required,
                    "detail": f"{kind} catalog missing locale {required}",
                },
            )
    key_sets = {loc: set(data) for loc, data in by_locale.items()}
    reference = key_sets["en"]
    for loc, keys in key_sets.items():
        if keys != reference:
            missing = reference - keys
            extra = keys - reference
            raise AppError(
                "EXT_I18N_PARITY",
                meta={
                    "owner": owner,
                    "locale": loc,
                    "detail": f"{loc} missing [{', '.join(sorted(missing))}],"
                    f" extra [{', '.join(sorted(extra))}]",
                },
            )


def _assert_placeholder_parity(owner: str, by_locale: dict[str, dict[str, str]]) -> None:
    reference = by_locale["en"]
    for key, template in reference.items():
        ref_ph = _placeholders(template)
        for loc, data in by_locale.items():
            if loc == "en":
                continue
            if _placeholders(data[key]) != ref_ph:
                raise AppError(
                    "EXT_I18N_PLACEHOLDER",
                    meta={"owner": owner, "locale": loc, "artifact_key": key},
                )


def _assert_namespace(owner: str, prefixes: tuple[str, ...], keys: set[str], *, kind: str) -> None:
    """Every key must start with at least one declared namespace prefix."""
    if not prefixes:
        return
    for key in keys:
        if kind == "ui" and not any(key.startswith(p) for p in prefixes):
            raise AppError(
                "EXT_I18N_NAMESPACE",
                meta={"owner": owner, "artifact_key": key, "namespace": ", ".join(prefixes)},
            )


def load_extension_i18n(package: ExtensionPackage) -> dict[str, int]:
    """Validate and register an extension's i18n catalogs. Returns counts."""
    artifacts = package.artifacts or {}
    i18n = artifacts.get("i18n") or {}
    owner = package.extension_id
    root = Path(package.root_dir or ".")
    # Canonical contract is ``namespace_prefixes`` (array); accept the legacy
    # singular ``namespace`` string for backward compatibility.
    if isinstance(i18n, dict):
        prefixes_raw = i18n.get("namespace_prefixes")
        if prefixes_raw:
            declared_ns = tuple(prefixes_raw)
        elif i18n.get("namespace"):
            declared_ns = (i18n["namespace"],)
        else:
            declared_ns = ()
    else:
        declared_ns = ()

    counts = {"ui": 0, "errors": 0}

    ui_map = i18n.get("ui") if isinstance(i18n, dict) else None
    if ui_map:
        ui_by_locale = _load_locale_files(root, owner, ui_map)
        _assert_locale_parity(owner, "ui", ui_by_locale)
        _assert_placeholder_parity(owner, ui_by_locale)
        _assert_namespace(owner, declared_ns, set(ui_by_locale["en"]), kind="ui")
        for locale, messages in ui_by_locale.items():
            _register(ui_messages, ui_messages.register_catalog, owner, locale, messages)
        counts["ui"] = len(ui_by_locale["en"])

    err_map = i18n.get("errors") if isinstance(i18n, dict) else None
    if err_map:
        err_by_locale = _load_locale_files(root, owner, err_map)
        _assert_locale_parity(owner, "errors", err_by_locale)
        _assert_placeholder_parity(owner, err_by_locale)
        for locale, messages in err_by_locale.items():
            _register(error_messages, error_messages.register_messages, owner, locale, messages)
        counts["errors"] = len(err_by_locale["en"])

    return counts


def unload_extension_i18n(package: ExtensionPackage) -> None:
    """Remove an extension's i18n catalogs (deactivation, plan 160 E6)."""
    ui_messages.clear_owner(package.extension_id)
    error_messages.clear_owner(package.extension_id)
