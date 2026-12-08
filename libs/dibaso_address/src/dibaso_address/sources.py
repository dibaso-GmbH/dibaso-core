"""Resolve a configured reference-address source to a local file.

``DIBASO_REFERENCE_ADDRESS_SOURCES`` maps countries to sources, e.g. ``"CH=open,AT=sample"``.
A source is ``sample`` (the file shipped in ``dibaso_address/samples``), ``open`` (the provider's
public download) or anything else, which is ``licensed``: a local path or an https URL that may
carry the customer's credentials. ``Source.location`` is what the load log records, so it never
carries credentials.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import httpx
from dibaso_common.errors import AppError
from dibaso_common.settings import get_setting

from dibaso_address.providers import PROVIDERS

SAMPLES = Path(__file__).parent / "samples"


@dataclass(frozen=True, slots=True)
class Source:
    kind: str
    location: str
    path: Path


def configured() -> dict[str, str]:
    raw = get_setting("DIBASO_REFERENCE_ADDRESS_SOURCES")
    pairs = (item.split("=", 1) for item in raw.split(",") if item.strip())
    return {country.strip().upper(): source.strip() for country, source in pairs}


async def fetch(country: str, source: str, workdir: Path) -> Source:
    if country not in PROVIDERS:
        raise AppError("REFERENCE_ADDRESS_COUNTRY_UNKNOWN", meta={"country": country})
    if source == "sample":
        path = SAMPLES / f"{country.lower()}.csv"
        return Source("sample", path.name, path)
    kind, location = (
        ("open", PROVIDERS[country].OPEN_URL) if source == "open" else ("licensed", source)
    )
    if not location.startswith("https://"):
        return Source(kind, location, Path(location))
    path = workdir / f"{country.lower()}.download"
    async with (
        httpx.AsyncClient(follow_redirects=True, timeout=httpx.Timeout(60.0)) as client,
        client.stream("GET", location) as response,
    ):
        response.raise_for_status()
        with path.open("wb") as out:
            async for chunk in response.aiter_bytes():
                out.write(chunk)
    return Source(kind, str(httpx.URL(location).copy_with(userinfo=b"")), path)
