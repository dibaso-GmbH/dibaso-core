"""UI label catalog resolver.

Per-locale, key-based UI label catalog. Use for entity titles, field
labels, cascade descriptions, dialog text — anything user-visible that
is NOT an AppError message.

Loading is lazy and cached; catalogs are bundled JSON files next to
this module.

Fallback chain: requested_locale -> "en" -> raw key (with WARN log).
The lint test ``tests/lint/test_ui_messages_key_parity.py`` is the
guardrail that prevents silent fallback in practice.

See ``_devel/022_delete_cascade_plan.yaml`` decision record DR11.
"""

from __future__ import annotations

import json
import logging
from functools import lru_cache
from pathlib import Path
from typing import Any

__all__ = ["resolve", "available_locales", "load_catalog"]

_LOG = logging.getLogger(__name__)
_HERE = Path(__file__).resolve().parent
_DEFAULT_LOCALE = "en"


@lru_cache(maxsize=8)
def load_catalog(locale: str) -> dict[str, str]:
    """Return the (cached) label catalog for ``locale`` or {} if missing."""
    path = _HERE / f"{locale}.json"
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def available_locales() -> list[str]:
    """Return locales for which a catalog file exists in this package."""
    return sorted(p.stem for p in _HERE.glob("*.json"))


def resolve(key: str, locale: str | None = None, **meta: Any) -> str:
    """Resolve a UI label key to a localised string.

    Lookup order: ``locale`` catalog, then ``en`` catalog, then ``key`` itself.
    A WARN is logged on each fallback so missing keys are visible in dev
    and CI.
    """
    requested = locale or _DEFAULT_LOCALE
    template = load_catalog(requested).get(key)
    if template is None and requested != _DEFAULT_LOCALE:
        template = load_catalog(_DEFAULT_LOCALE).get(key)
        if template is not None:
            _LOG.warning(
                "ui_label_missing locale=%s key=%s fallback=en", requested, key
            )
    if template is None:
        _LOG.warning(
            "ui_label_missing locale=%s key=%s fallback=raw_key", requested, key
        )
        return key
    if not meta:
        return template
    try:
        return template.format(**meta)
    except (KeyError, IndexError):
        # Missing placeholder values should not crash UI rendering;
        # return the template unformatted and log.
        _LOG.warning("ui_label_format_failed key=%s meta_keys=%s", key, list(meta))
        return template
