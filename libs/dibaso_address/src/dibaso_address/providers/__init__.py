"""Country providers: each parses its official source into ``RefAddress`` rows.

A provider module exposes ``SAMPLE`` (its file or directory in ``dibaso_address/samples``),
``open_url()``, ``licence(path)`` and ``parse(path) -> Iterator[RefAddress]``; the first house number
of a row is the official form, the others are accepted spellings. ``PROVIDERS`` maps ISO country
codes to modules.
"""

from __future__ import annotations

from dibaso_address.providers import at, ch, cz, de, fr

PROVIDERS = {"AT": at, "CH": ch, "CZ": cz, "DE": de, "FR": fr}
