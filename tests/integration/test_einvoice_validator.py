"""KoSIT validator container (infra/kosit) through dibaso_einvoice.validate: the recorded verdicts of the test suite hold live, a missing buyer reference is rejected, faults are AppErrors."""

import json
from pathlib import Path

import httpx
import pytest
from dibaso_common.errors import AppError
from dibaso_einvoice.validation import validate

pytestmark = pytest.mark.integration

ROOT = Path(__file__).parents[2]
FIXTURES = ROOT / "tests" / "fixtures" / "einvoice"
SUITE = [
    (path, json.loads((path.parent / "validator_results.json").read_text())[path.name])
    for folder in ("kosit", "handmade")
    for path in sorted((FIXTURES / folder).glob("*.xml"))
]


async def test_suite_verdicts_hold_live(validator_url):
    async with httpx.AsyncClient(base_url=validator_url, timeout=60) as client:
        for path, recorded in SUITE:
            result = await validate(client, path.read_bytes())
            assert result.accepted, path.name
            assert {m.code: m.level for m in result.messages} == recorded["messages"], path.name


async def test_missing_buyer_reference_is_rejected(validator_url):
    xml = (FIXTURES / "handmade" / "rechnung_380_skonto.xml").read_bytes()
    async with httpx.AsyncClient(base_url=validator_url, timeout=60) as client:
        result = await validate(
            client, xml.replace(b"<cbc:BuyerReference>4711-EINKAUF</cbc:BuyerReference>", b"")
        )
    assert not result.accepted
    assert {m.code: m.level for m in result.messages} == {"BR-DE-15": "error"}
    assert b"BR-DE-15" in result.report


@pytest.mark.parametrize(
    ("base_url", "body", "code"),
    [
        (None, b"Rechnung 4711", "EINVOICE_VALIDATOR_FAILED"),
        ("http://127.0.0.1:9", b"<x/>", "EINVOICE_VALIDATOR_UNAVAILABLE"),
    ],
)
async def test_faults_are_app_errors(validator_url, base_url, body, code):
    async with httpx.AsyncClient(base_url=base_url or validator_url, timeout=60) as client:
        with pytest.raises(AppError) as exc:
            await validate(client, body)
    assert exc.value.code == code
