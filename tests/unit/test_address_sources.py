from __future__ import annotations

from pathlib import Path

import pytest
from dibaso_address import sources
from dibaso_common.errors import AppError


def test_configured(monkeypatch):
    monkeypatch.setenv("DIBASO_REFERENCE_ADDRESS_SOURCES", " ch=open, AT=/data/at.csv ,")
    assert sources.configured() == {"CH": "open", "AT": "/data/at.csv"}


async def test_sample_and_local_licensed(tmp_path):
    sample = await sources.fetch("CH", "sample", tmp_path)
    assert (sample.kind, sample.path.is_file()) == ("sample", True)
    licensed = await sources.fetch("CH", "/data/ch.csv", tmp_path)
    assert (licensed.kind, licensed.location, licensed.path) == (
        "licensed",
        "/data/ch.csv",
        Path("/data/ch.csv"),
    )


async def test_unknown_country(tmp_path):
    with pytest.raises(AppError) as exc:
        await sources.fetch("XX", "sample", tmp_path)
    assert exc.value.code == "REFERENCE_ADDRESS_COUNTRY_UNKNOWN"


async def test_no_open_source(tmp_path):
    with pytest.raises(AppError) as exc:
        await sources.fetch("DE", "open", tmp_path)
    assert exc.value.code == "REFERENCE_ADDRESS_NO_OPEN_SOURCE"
