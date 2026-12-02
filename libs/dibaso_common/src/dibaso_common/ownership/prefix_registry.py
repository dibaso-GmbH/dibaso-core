"""Framework vs extension key/code ownership registry (plan 160 E1).

The framework reserves a fixed set of UI label prefixes and AppError code
prefixes. Extension catalogs MUST NOT register keys/codes under those
reserved prefixes — doing so raises ``EXT_FORBIDDEN_PREFIX`` so removable
extension text can never silently shadow framework text.

Extensions declare the namespace prefixes they own (from their manifest
``artifacts.i18n.namespace_prefixes``) via :class:`PrefixRegistry`. The
registry can then attribute any key/code to its owner for telemetry and
the labels-endpoint ``ownership`` map.

This module imports nothing from :mod:`dibaso_common.errors` at module
load time to avoid an import cycle (errors -> error_messages -> ownership).
``AppError`` is imported lazily inside the assertion helpers.
"""

from __future__ import annotations

from collections.abc import Iterable

# Framework-reserved UI label prefixes. Extension catalogs may not register
# keys beginning with any of these. Source of truth for plan 152
# key_naming_convention and plan 160 E1.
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

# Framework-reserved AppError code prefixes.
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
    """True if *key* belongs to a framework-reserved UI namespace."""
    return any(key.startswith(prefix) for prefix in FRAMEWORK_UI_PREFIXES)


def is_framework_error_code(code: str) -> bool:
    """True if *code* belongs to a framework-reserved error namespace."""
    return any(code.startswith(prefix) for prefix in FRAMEWORK_ERROR_PREFIXES)


def assert_extension_ui_key(key: str, *, owner: str) -> None:
    """Raise ``EXT_FORBIDDEN_PREFIX`` if an extension registers a framework key."""
    if is_framework_ui_key(key):
        from dibaso_common.errors import AppError

        raise AppError(
            "EXT_FORBIDDEN_PREFIX",
            meta={"owner": owner, "artifact_kind": "ui_label", "artifact_key": key},
        )


def assert_extension_error_code(code: str, *, owner: str) -> None:
    """Raise ``EXT_FORBIDDEN_PREFIX`` if an extension registers a framework code."""
    if is_framework_error_code(code):
        from dibaso_common.errors import AppError

        raise AppError(
            "EXT_FORBIDDEN_PREFIX",
            meta={"owner": owner, "artifact_kind": "error_code", "artifact_key": code},
        )


class PrefixRegistry:
    """Maps owners to the namespace prefixes they declare ownership of.

    Used by the composition runtime loader to attribute every registered
    key/code to an owner (framework or a specific extension version) for the
    labels-endpoint ``ownership`` map and missing-key telemetry.
    """

    def __init__(self) -> None:
        # prefix -> owner. Longest-prefix-wins on lookup.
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
        """Return the owner of *key* by longest declared prefix, else None."""
        best: tuple[int, str] | None = None
        for prefix, owner in self._prefixes.items():
            if key.startswith(prefix) and (best is None or len(prefix) > best[0]):
                best = (len(prefix), owner)
        if best is not None:
            return best[1]
        if is_framework_ui_key(key) or is_framework_error_code(key):
            return "framework"
        return None

    def forbidden_in_base(self) -> tuple[str, ...]:
        """Prefixes declared by extensions that must never appear in base catalogs."""
        return tuple(sorted(self._prefixes))

    def clear(self) -> None:
        self._prefixes.clear()
