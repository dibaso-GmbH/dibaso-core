"""Framework-reserved key/code prefixes and the registry of prefixes extensions own (plan 160 E1).

An extension registering under a framework prefix gets ``EXT_FORBIDDEN_PREFIX``, so removable text never
shadows framework text. ``AppError`` is imported lazily: errors -> error_messages -> ownership is a cycle.
"""

from collections.abc import Iterable

FRAMEWORK_UI_PREFIXES: tuple[str, ...] = (
    "page.",
    "nav.",
    "toast.",
    "dialog.",
    "form.",
    "common.",
    "auth.",
    "settings.",
    "workflow.",
    "task.",
    "search.",
    "notification.",
    "grid.",
    "renderer.",
    "omnibar.",
    "annotation.",
    "approval.",
    "banner.",
    "panel.",
    "card.",
    "entity.",
    "ui.",
)

FRAMEWORK_ERROR_PREFIXES: tuple[str, ...] = (
    "AUTH_",
    "AUTHZ_",
    "VALIDATION_",
    "HTTP_",
    "WF_",
    "AI_",
    "DB_",
    "INTERNAL_",
    "EXT_",
    "ENTITY_",
    "ETAG_",
    "BUSINESS_KEY_",
    "PK_RENAME_",
    "PREFS_",
    "SETTINGS_",
    "OMNIBAR_",
    "MCP_",
    "CAPTCHA_",
    "COMP_",
    "HITL_",
    "QC_",
    "CONFIG_",
    "SERVICE_",
    "WEB_PUSH_",
    "EC_",
    "MASTER_DATA_",
)


def is_framework_ui_key(key: str) -> bool:
    return key.startswith(FRAMEWORK_UI_PREFIXES)


def is_framework_error_code(code: str) -> bool:
    return code.startswith(FRAMEWORK_ERROR_PREFIXES)


def assert_extension_ui_key(key: str, *, owner: str) -> None:
    if is_framework_ui_key(key):
        from dibaso_common.errors import AppError

        raise AppError(
            "EXT_FORBIDDEN_PREFIX",
            meta={"owner": owner, "artifact_kind": "ui_label", "artifact_key": key},
        )


def assert_extension_error_code(code: str, *, owner: str) -> None:
    if is_framework_error_code(code):
        from dibaso_common.errors import AppError

        raise AppError(
            "EXT_FORBIDDEN_PREFIX",
            meta={"owner": owner, "artifact_kind": "error_code", "artifact_key": code},
        )


class PrefixRegistry:
    """Prefix -> owning extension, for the labels ``ownership`` map and missing-key telemetry."""

    def __init__(self) -> None:
        self._prefixes: dict[str, str] = {}

    def register(self, owner: str, prefixes: Iterable[str]) -> None:
        for prefix in prefixes:
            existing = self._prefixes.get(prefix)
            if existing is not None and existing != owner:
                from dibaso_common.errors import AppError

                raise AppError(
                    "EXT_FORBIDDEN_PREFIX",
                    meta={
                        "owner": owner,
                        "artifact_kind": "namespace_prefix",
                        "artifact_key": prefix,
                        "conflicts_with": existing,
                    },
                )
            self._prefixes[prefix] = owner

    def owner_for(self, key: str) -> str | None:
        """Owner of the longest declared prefix of *key*, else ``framework`` or None."""
        matches = [prefix for prefix in self._prefixes if key.startswith(prefix)]
        if matches:
            return self._prefixes[max(matches, key=len)]
        if is_framework_ui_key(key) or is_framework_error_code(key):
            return "framework"
        return None

    def forbidden_in_base(self) -> tuple[str, ...]:
        return tuple(sorted(self._prefixes))

    def clear(self) -> None:
        self._prefixes.clear()
