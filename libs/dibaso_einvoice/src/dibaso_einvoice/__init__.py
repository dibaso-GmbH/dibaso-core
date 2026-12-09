"""E-invoice formats (plan 198): decode an inbound XRechnung (UBL) into the EN 16931 model with plausibility findings."""

import re
from typing import Any

from .checks import run_checks
from .detect import parse_invoice
from .model import DecodedInvoice, DecoderInfo
from .ubl import read_ubl

_XR_VERSION = re.compile(r"urn:xeinkauf\.de:kosit:xrechnung_(\d+\.\d+)")
_CVD_VERSION = re.compile(r"urn:xeinkauf\.de:kosit:xrechnung:cvd_(\d+\.\d+)")
_EXTENSION = "#conformant#urn:xeinkauf.de:kosit:extension:xrechnung_"


def _specification(spec: str | None) -> dict[str, Any]:
    if not spec:
        return {}
    version = _XR_VERSION.search(spec)
    if not version:
        return {"specification": "EN 16931" if spec.startswith("urn:cen.eu:en16931:2017") else None}
    extension = _EXTENSION in spec
    cvd = _CVD_VERSION.search(spec)
    name = (
        f"XRechnung {version.group(1)}"
        + (" Extension" if extension else "")
        + (f" CVD {cvd.group(1)}" if cvd else "")
    )
    return {
        "specification": name,
        "xrechnung_version": version.group(1),
        "is_xrechnung_extension": extension,
        "is_cvd": bool(cvd),
    }


def decode(data: bytes, **parse_options: Any) -> DecodedInvoice:
    """Decode an e-invoice; raises AppError EINVOICE_* for input that is not a readable XRechnung UBL."""
    invoice, kind, findings = read_ubl(parse_invoice(data, **parse_options))
    control = invoice.process_control
    info = DecoderInfo(
        syntax="UBL",
        document_kind=kind,
        **_specification(control.specification_identifier if control else None),
    )
    return DecodedInvoice(
        decoder=info, invoice=invoice, findings=findings + run_checks(invoice, info)
    )


def _prune(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: v for k, v in ((k, _prune(v)) for k, v in value.items()) if v not in ([], {})}
    if isinstance(value, list):
        return [_prune(v) for v in value]
    return value


def to_dict(result: DecodedInvoice) -> dict[str, Any]:
    """JSON-ready dict without None values and empty lists or objects."""
    data = result.model_dump(mode="json", exclude_none=True)
    data["invoice"] = _prune(data["invoice"])
    return data


def json_schema() -> dict[str, Any]:
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "urn:dibaso:einvoice:decoded-invoice:1",
        **DecodedInvoice.model_json_schema(mode="serialization"),
    }
