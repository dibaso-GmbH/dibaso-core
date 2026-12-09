"""KoSIT validator client (plan 198 E0b): posts an e-invoice to the validator daemon and returns its verdict, messages and report."""

from dataclasses import dataclass

import httpx
from defusedxml.ElementTree import fromstring
from dibaso_common.errors import AppError

VERDICT = {200: True, 406: False}


@dataclass(frozen=True)
class ValidatorMessage:
    code: str
    level: str
    text: str


@dataclass(frozen=True)
class Validation:
    accepted: bool
    messages: list[ValidatorMessage]
    report: bytes


async def validate(client: httpx.AsyncClient, xml: bytes) -> Validation:
    """Validate with the daemon at ``client.base_url``; the report is the evidence to archive."""
    try:
        response = await client.post("/", content=xml, headers={"Content-Type": "application/xml"})
    except httpx.HTTPError as exc:
        raise AppError("EINVOICE_VALIDATOR_UNAVAILABLE") from exc
    if response.status_code not in VERDICT:
        raise AppError("EINVOICE_VALIDATOR_FAILED", meta={"status": response.status_code})
    messages = [
        ValidatorMessage(
            code=el.get("code", ""), level=el.get("level", ""), text=(el.text or "").strip()
        )
        for el in fromstring(response.content).iter(
            "{http://www.xoev.de/de/validator/varl/1}message"
        )
    ]
    return Validation(
        accepted=VERDICT[response.status_code], messages=messages, report=response.content
    )
