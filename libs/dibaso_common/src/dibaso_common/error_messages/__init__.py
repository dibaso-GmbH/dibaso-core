"""AppError message templates: ``<locale>.json`` in this directory plus extension-registered catalogs.

``resolve_message("WF_DEFINITION_NOT_FOUND", locale="de-DE", slug="x")`` walks ``de-DE`` -> ``de`` -> ``en``
and fills ``{placeholders}`` with ``str.format_map``.
"""

from pathlib import Path
from typing import Any

from ..ownership import assert_extension_error_code
from ..ownership.catalog import DEFAULT_LANGUAGE, OwnedCatalog

__all__ = [
    "DEFAULT_LANGUAGE",
    "clear_owner",
    "clear_registered_messages",
    "list_codes",
    "owner_of",
    "registered_messages",
    "register_messages",
    "resolve_message",
]

_CATALOG = OwnedCatalog(Path(__file__).parent, "Error code", assert_extension_error_code)


def register_messages(*, owner: str, locale: str, messages: dict[str, str]) -> None:
    """Register extension-owned templates; a code may only be re-registered with the same template."""
    _CATALOG.register(owner, locale, messages)


def clear_registered_messages() -> None:
    _CATALOG.extensions.clear()


def clear_owner(owner: str) -> None:
    _CATALOG.clear_owner(owner)


def owner_of(code: str, locale: str = DEFAULT_LANGUAGE) -> str:
    return _CATALOG.owner_of(code, locale)


def registered_messages() -> dict[str, dict[str, str]]:
    return _CATALOG.registered()


def resolve_message(code: str, locale: str = DEFAULT_LANGUAGE, **kwargs: Any) -> str:
    """The template for *code* filled from *kwargs*; the raw template if a placeholder is missing, *code* if unknown."""
    found = _CATALOG.lookup(code, locale)
    if found is None:
        return code
    template = found[0]
    try:
        return template.format_map(kwargs) if kwargs else template
    except KeyError, IndexError:
        return template


def list_codes(locale: str = DEFAULT_LANGUAGE) -> list[str]:
    return sorted(set(_CATALOG.base(locale)) | set(_CATALOG.extensions.get(locale, {})))
