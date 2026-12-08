"""Read-only card view synthesised from the entity schema and the role profile's default columns, for plugins without a curated one."""

from typing import Any


def build_default_card_view(
    entity_schema: dict[str, Any], role_profile: dict[str, Any] | None, view_key: str = "default"
) -> dict[str, Any]:
    visible_keys = role_profile.get("defaultVisibleColumns") if role_profile else None
    fields = [
        f
        for f in entity_schema.get("fields", [])
        if f.get("visibleByDefault", True) and (not visible_keys or f["key"] in visible_keys)
    ]
    primary = [f["key"] for f in fields if f.get("importance") == "primary"]
    secondary = [f["key"] for f in fields if f.get("importance") != "primary"]
    sections = [
        {
            "key": key,
            "title": title,
            "titleKey": f"card.section.{title_key}.title",
            "kind": "section",
            "importance": importance,
            "fields": keys,
        }
        for key, title, title_key, importance, keys in (
            ("primary", "Overview", "overview", "primary", primary),
            ("details", "Details", "details", "secondary", secondary),
        )
        if keys
    ]
    return {
        "entity": entity_schema.get("entity"),
        "viewKey": view_key,
        "header": {
            "titleField": (primary or [f["key"] for f in fields] or ["id"])[0],
            "subtitleFields": [],
        },
        "tabs": [
            {
                "key": "main",
                "title": "Main",
                "titleKey": "card.tab.main.title",
                "sections": sections,
            }
        ],
    }
