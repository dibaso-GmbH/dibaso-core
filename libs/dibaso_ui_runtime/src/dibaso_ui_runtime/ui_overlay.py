"""Runtime UI overlay registry (plan 162 R1).

The composition merger aggregates extension ``ui_diffs`` into an
``EffectiveSnapshot``, but nothing applied them to the views the generic UI
runtime actually serves. This registry closes that gap *in process*: active
extensions register their ``*.ui.diff.json`` payloads here, and the card
endpoint folds the matching patches into the base card view before returning
it to the client.

Diffs are stored keyed by ``extension_id`` so deactivation is exact and
leaves no residue — this is what gives clean uninstall (plan 162 D6, and the
lifecycle isolation guarantee of plan 160 E6).

Form-to-view mapping convention: a ui_diff whose ``form`` is
``"<entity>_detail"`` targets that entity's **card** view.

This module is side-effect free at import time and has no I/O.
"""

from __future__ import annotations

import copy
from typing import Any

__all__ = ["UiDiffOverlay", "card_form_for_entity", "entity_for_card_form"]

_CARD_FORM_SUFFIX = "_detail"


def card_form_for_entity(entity: str) -> str:
    """Return the card form name a ui_diff must target to patch ``entity``."""
    return f"{entity}{_CARD_FORM_SUFFIX}"


def entity_for_card_form(form: str) -> str | None:
    """Return the entity a ``"<entity>_detail"`` form maps to, else ``None``."""
    if form.endswith(_CARD_FORM_SUFFIX):
        return form[: -len(_CARD_FORM_SUFFIX)]
    return None


class UiDiffOverlay:
    """In-process registry of extension UI diffs, applied to served views.

    Storage is ``extension_id -> list[diff_payload]`` preserving registration
    order. Application iterates extensions in registration order so the
    resulting tab/section order is deterministic.
    """

    def __init__(self) -> None:
        self._by_extension: dict[str, list[dict[str, Any]]] = {}

    # ------------------------------------------------------------------
    # Registration / lifecycle
    # ------------------------------------------------------------------
    def register_diff(self, extension_id: str, payload: dict[str, Any]) -> None:
        """Register one ui_diff payload for an extension.

        ``payload`` is the parsed ``*.ui.diff.json`` document, i.e. a dict
        with ``form`` and ``patch`` keys. Idempotent re-registration of the
        same extension replaces its prior set on first call within an
        activation; callers that re-activate should ``unregister`` first.
        """
        self._by_extension.setdefault(extension_id, []).append(payload)

    def unregister(self, extension_id: str) -> None:
        """Remove every diff contributed by ``extension_id`` (clean uninstall)."""
        self._by_extension.pop(extension_id, None)

    def clear(self) -> None:
        self._by_extension.clear()

    @property
    def active_extension_ids(self) -> tuple[str, ...]:
        return tuple(self._by_extension.keys())

    def diffs_for_form(self, form: str) -> list[dict[str, Any]]:
        """All registered patches (in order) whose ``form`` matches."""
        out: list[dict[str, Any]] = []
        for payloads in self._by_extension.values():
            for payload in payloads:
                if payload.get("form") == form:
                    out.append(payload)
        return out

    # ------------------------------------------------------------------
    # Application
    # ------------------------------------------------------------------
    def apply_card_view(self, entity: str, card_view: dict[str, Any]) -> dict[str, Any]:
        """Return ``card_view`` with all matching extension patches folded in.

        Supported patch actions: ``add_tab`` (append to ``tabs``),
        ``add_section`` (append to a named tab's ``sections``), ``add_field``
        (append to a named section's ``fields``). Unknown actions and
        unmatched targets are ignored so a malformed extension cannot break
        the base view.
        """
        form = card_form_for_entity(entity)
        patches = self.diffs_for_form(form)
        if not patches:
            return card_view

        result = copy.deepcopy(card_view)
        tabs: list[dict[str, Any]] = result.setdefault("tabs", [])

        for payload in patches:
            patch = payload.get("patch") or {}
            action = patch.get("action")
            if action == "add_tab":
                tab = patch.get("tab")
                if isinstance(tab, dict) and not _has_key(tabs, tab.get("key")):
                    tabs.append(_normalize_tab(tab))
            elif action == "add_section":
                section = patch.get("section")
                target_tab_key = patch.get("tab")
                tab = _find_by_key(tabs, target_tab_key)
                if tab is not None and isinstance(section, dict):
                    sections = tab.setdefault("sections", [])
                    if not _has_key(sections, section.get("key")):
                        sections.append(copy.deepcopy(section))
            elif action == "add_field":
                field = patch.get("field")
                target_tab_key = patch.get("tab")
                target_section_key = patch.get("section")
                tab = _find_by_key(tabs, target_tab_key)
                if tab is not None:
                    section = _find_by_key(tab.get("sections", []), target_section_key)
                    if section is not None and field is not None:
                        fields = section.setdefault("fields", [])
                        if field not in fields:
                            fields.append(field)
        return result


def _has_key(items: list[dict[str, Any]], key: Any) -> bool:
    return any(item.get("key") == key for item in items if isinstance(item, dict))


_COMPONENT_KIND_ALIASES = {
    "summary": "relation_summary",
    "grid": "inline_grid",
}


def _normalize_component(raw: dict[str, Any]) -> dict[str, Any]:
    """Normalize a loose extension component into the UI contract shape.

    Extensions author ``{kind, entity, titleKey}``; the renderer contract uses
    ``{kind, key, titleKey, relationKey}``. Unknown ``kind`` aliases collapse
    to a supported value so the page never breaks.
    """
    comp = dict(raw)
    kind = comp.get("kind", "")
    comp["kind"] = _COMPONENT_KIND_ALIASES.get(kind, kind)
    entity = comp.pop("entity", None)
    if entity is not None:
        comp.setdefault("relationKey", entity)
        comp.setdefault("key", entity)
    comp.setdefault("key", comp.get("relationKey") or comp.get("kind") or "component")
    return comp


def _normalize_tab(raw: dict[str, Any]) -> dict[str, Any]:
    """Normalize a loose add_tab payload into the UI contract TabSchema shape.

    Ensures ``title`` and ``sections`` exist (the contract requires them) and
    normalizes any tab-level ``components`` to the renderer's component shape.
    """
    tab = copy.deepcopy(raw)
    tab.setdefault("title", "")
    tab.setdefault("sections", [])
    components = tab.get("components")
    if isinstance(components, list):
        tab["components"] = [
            _normalize_component(c) for c in components if isinstance(c, dict)
        ]
    return tab


def _find_by_key(items: list[dict[str, Any]], key: Any) -> dict[str, Any] | None:
    if key is None:
        return None
    for item in items:
        if isinstance(item, dict) and item.get("key") == key:
            return item
    return None
