"""In-process registry of extension ``*.ui.diff.json`` patches, keyed by extension for clean uninstall; a diff whose ``form`` is ``"<entity>_detail"`` patches that entity's card view."""

import copy
from typing import Any

_COMPONENT_KIND_ALIASES = {"summary": "relation_summary", "grid": "inline_grid"}


def _has_key(items: list[Any], key: Any) -> bool:
    return any(isinstance(i, dict) and i.get("key") == key for i in items)


def _find_by_key(items: list[Any], key: Any) -> dict[str, Any] | None:
    if key is None:
        return None
    return next((i for i in items if isinstance(i, dict) and i.get("key") == key), None)


def _normalize_component(raw: dict[str, Any]) -> dict[str, Any]:
    comp = dict(raw)
    comp["kind"] = _COMPONENT_KIND_ALIASES.get(comp.get("kind", ""), comp.get("kind", ""))
    entity = comp.pop("entity", None)
    if entity is not None:
        comp.setdefault("relationKey", entity)
        comp.setdefault("key", entity)
    comp.setdefault("key", comp.get("relationKey") or comp.get("kind") or "component")
    return comp


def _normalize_tab(raw: dict[str, Any]) -> dict[str, Any]:
    tab = copy.deepcopy(raw)
    tab.setdefault("title", "")
    tab.setdefault("sections", [])
    if isinstance(tab.get("components"), list):
        tab["components"] = [
            _normalize_component(c) for c in tab["components"] if isinstance(c, dict)
        ]
    return tab


def _add_tab(tabs: list[Any], patch: dict[str, Any]) -> None:
    tab = patch.get("tab")
    if isinstance(tab, dict) and not _has_key(tabs, tab.get("key")):
        tabs.append(_normalize_tab(tab))


def _add_section(tabs: list[Any], patch: dict[str, Any]) -> None:
    tab = _find_by_key(tabs, patch.get("tab"))
    section = patch.get("section")
    if tab is not None and isinstance(section, dict):
        sections = tab.setdefault("sections", [])
        if not _has_key(sections, section.get("key")):
            sections.append(copy.deepcopy(section))


def _add_field(tabs: list[Any], patch: dict[str, Any]) -> None:
    tab = _find_by_key(tabs, patch.get("tab"))
    section = _find_by_key(tab.get("sections", []), patch.get("section")) if tab else None
    field = patch.get("field")
    if section is not None and field is not None:
        fields = section.setdefault("fields", [])
        if field not in fields:
            fields.append(field)


_ACTIONS = {"add_tab": _add_tab, "add_section": _add_section, "add_field": _add_field}


class UiDiffOverlay:
    def __init__(self) -> None:
        self._by_extension: dict[str, list[dict[str, Any]]] = {}

    def register_diff(self, extension_id: str, payload: dict[str, Any]) -> None:
        self._by_extension.setdefault(extension_id, []).append(payload)

    def unregister(self, extension_id: str) -> None:
        self._by_extension.pop(extension_id, None)

    @property
    def active_extension_ids(self) -> tuple[str, ...]:
        return tuple(self._by_extension)

    def apply_card_view(self, entity: str, card_view: dict[str, Any]) -> dict[str, Any]:
        """Fold matching patches in registration order; unknown actions and missing targets are ignored."""
        form = f"{entity}_detail"
        patches = [p for ps in self._by_extension.values() for p in ps if p.get("form") == form]
        if not patches:
            return card_view
        result = copy.deepcopy(card_view)
        tabs = result.setdefault("tabs", [])
        for payload in patches:
            patch = payload.get("patch") or {}
            action = _ACTIONS.get(patch.get("action"))
            if action:
                action(tabs, patch)
        return result
