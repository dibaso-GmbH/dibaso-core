"""Thin wrapper over ``dibaso_common.ui_messages`` for the UI runtime.

Exists so that runtime call sites do not import the catalog module
directly — making it easy to later swap in a request-cached resolver
or a database-backed override store without changing call sites.

See ``_devel/020_delete_cascade_plan.yaml`` decision record DR11.
"""

from __future__ import annotations


from typing import Any

from dibaso_common.ui_messages import available_locales as _available_locales
from dibaso_common.ui_messages import resolve as _resolve

__all__ = ["LabelsResolver"]


class LabelsResolver:
    """Default labels resolver backed by the bundled JSON catalogs."""

    def resolve(self, key: str, locale: str | None = None, **meta: Any) -> str:
        return _resolve(key, locale, **meta)

    def available_locales(self) -> list[str]:
        return _available_locales()
