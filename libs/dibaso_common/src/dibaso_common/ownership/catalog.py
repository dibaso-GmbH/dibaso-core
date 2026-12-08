"""Locale-keyed text catalog: bundled ``<locale>.json`` base files plus extension entries that carry their owner.

Lookups walk ``de-DE`` -> ``de`` -> ``en``. An extension may re-register a key only with the same text, and
never with text that differs from the framework base.
"""

import json
from collections import defaultdict
from collections.abc import Callable
from functools import lru_cache
from pathlib import Path

DEFAULT_LANGUAGE = "en"


@lru_cache(maxsize=16)
def _load_json(path: Path) -> dict[str, str]:
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def locale_chain(locale: str | None) -> list[str]:
    requested = locale or DEFAULT_LANGUAGE
    language = requested.split("-", 1)[0].lower()
    return list(dict.fromkeys([requested, language, DEFAULT_LANGUAGE]))


class OwnedCatalog:
    def __init__(
        self, directory: Path, kind: str, assert_extension_key: Callable[..., None]
    ) -> None:
        self._dir = directory
        self._kind = kind
        self._assert_extension_key = assert_extension_key
        self.extensions: defaultdict[str, dict[str, tuple[str, str]]] = defaultdict(dict)

    def base(self, locale: str) -> dict[str, str]:
        return _load_json(self._dir / f"{locale}.json")

    def register(self, owner: str, locale: str, messages: dict[str, str]) -> None:
        catalog = self.extensions[locale]
        base = self.base(locale)
        for key, text in messages.items():
            self._assert_extension_key(key, owner=owner)
            existing = catalog.get(key)
            if existing is not None and existing[1] != text:
                raise ValueError(f"{self._kind} {key!r} already registered by {existing[0]!r}")
            if key in base and base[key] != text:
                raise ValueError(f"{self._kind} {key!r} conflicts with framework base catalog")
            catalog[key] = (owner, text)

    def clear_owner(self, owner: str) -> None:
        for catalog in self.extensions.values():
            for key in [k for k, (own, _) in catalog.items() if own == owner]:
                del catalog[key]

    def owner_of(self, key: str, locale: str) -> str:
        """Extension owner in *locale* or English, ``framework`` for a base key, else ``unknown``."""
        for loc in (locale, DEFAULT_LANGUAGE):
            if key in self.extensions.get(loc, {}):
                return self.extensions[loc][key][0]
        if key in self.base(DEFAULT_LANGUAGE) or key in self.base(locale):
            return "framework"
        return "unknown"

    def registered(self) -> dict[str, dict[str, str]]:
        return {
            locale: {key: text for key, (_, text) in catalog.items()}
            for locale, catalog in self.extensions.items()
        }

    def lookup(self, key: str, locale: str | None) -> tuple[str, str] | None:
        """``(text, matched locale)`` along the chain, extension entries before the base; None if absent."""
        for loc in locale_chain(locale):
            registered = self.extensions.get(loc, {}).get(key)
            if registered is not None:
                return registered[1], loc
            text = self.base(loc).get(key)
            if text is not None:
                return text, loc
        return None
