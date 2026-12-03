"""Default CardView builder.

If a plugin does not ship a hand-curated CardViewSchema for a given
view_key, the runtime can synthesise one from the EntitySchema +
RoleProfile.defaultVisibleColumns intersection.

This guarantees that even a freshly-registered entity has a usable
read-only card view immediately.
"""

from __future__ import annotations

from typing import Any

__all__ = ["build_default_card_view"]


def build_default_card_view(
    entity_schema: dict[str, Any],
    role_profile: dict[str, Any] | None,
    view_key: str = "default",
) -> dict[str, Any]:
    visible_keys = role_profile.get("defaultVisibleColumns") if role_profile else None
    fields = entity_schema.get("fields", [])
    if visible_keys:
        keep = [
            f["key"] for f in fields if f["key"] in visible_keys and f.get("visibleByDefault", True)
        ]
    else:
        keep = [f["key"] for f in fields if f.get("visibleByDefault", True)]

    primary = [
        k
        for k, f in ((f["key"], f) for f in fields)
        if f.get("importance") == "primary" and k in keep
    ]
    secondary = [
        k
        for k, f in ((f["key"], f) for f in fields)
        if f.get("importance") != "primary" and k in keep
    ]

    sections: list[dict[str, Any]] = []
    if primary:
        sections.append(
            {
                "key": "primary",
                "title": "Overview",
                "titleKey": "card.section.overview.title",
                "kind": "section",
                "importance": "primary",
                "fields": primary,
            }
        )
    if secondary:
        sections.append(
            {
                "key": "details",
                "title": "Details",
                "titleKey": "card.section.details.title",
                "kind": "section",
                "importance": "secondary",
                "fields": secondary,
            }
        )

    title_field = (primary or keep or ["id"])[0]
    return {
        "entity": entity_schema.get("entity"),
        "viewKey": view_key,
        "header": {"titleField": title_field, "subtitleFields": []},
        "tabs": [
            {
                "key": "main",
                "title": "Main",
                "titleKey": "card.tab.main.title",
                "sections": sections,
            }
        ],
    }
