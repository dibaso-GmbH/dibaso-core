"""Country providers: each parses its official source into ``RefAddress`` rows.

A provider module exposes ``OPEN_URL`` (None when the country has no open source), ``LICENCE``
and ``parse(path) -> Iterator[RefAddress]``. ``PROVIDERS`` maps ISO country codes to modules.
"""

from __future__ import annotations

from dibaso_address.providers import ch

PROVIDERS = {"CH": ch}
