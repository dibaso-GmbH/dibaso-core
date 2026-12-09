"""Safe parsing and format recognition of an inbound e-invoice: XRechnung UBL Invoice and CreditNote, also inside a Peppol SBDH envelope; CII and PDF are recognised and refused."""

import xml.etree.ElementTree as ET

from defusedxml import DefusedXmlException
from defusedxml.ElementTree import fromstring
from dibaso_common.errors import AppError

NS_UBL_INVOICE = "urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
NS_UBL_CREDITNOTE = "urn:oasis:names:specification:ubl:schema:xsd:CreditNote-2"
NS_SBDH = "http://www.unece.org/cefact/namespaces/StandardBusinessDocumentHeader"
ROOTS = {
    (NS_UBL_INVOICE, "Invoice"): "ubl",
    (NS_UBL_CREDITNOTE, "CreditNote"): "ubl",
    ("urn:un:unece:uncefact:data:standard:CrossIndustryInvoice:100", "CrossIndustryInvoice"): "cii",
}
MAX_BYTES = 100 * 1024 * 1024


def split_tag(tag: str) -> tuple[str, str]:
    if tag.startswith("{"):
        ns, _, local = tag[1:].partition("}")
        return ns, local
    return "", tag


def _invoice_root(root: ET.Element) -> ET.Element:
    ns, local = split_tag(root.tag)
    if (ns, local) == (NS_SBDH, "StandardBusinessDocument"):
        inner = next((child for child in root if split_tag(child.tag)[0] != NS_SBDH), None)
        if inner is not None:
            return _invoice_root(inner)
    return root


def parse_invoice(data: bytes, max_bytes: int = MAX_BYTES) -> ET.Element:
    """Return the UBL root element; refuse oversize, unsafe, non-XML and unsupported input."""
    if len(data) > max_bytes:
        raise AppError("EINVOICE_TOO_LARGE", meta={"size": len(data), "max_bytes": max_bytes})
    if data.lstrip()[:5] == b"%PDF-":
        raise AppError("EINVOICE_FORMAT_UNSUPPORTED", meta={"format": "pdf"})
    try:
        root = _invoice_root(fromstring(data, forbid_dtd=True))
    except DefusedXmlException as exc:
        raise AppError("EINVOICE_UNSAFE_XML") from exc
    except ET.ParseError as exc:
        raise AppError("EINVOICE_INVALID_XML", meta={"detail": str(exc)}) from exc
    match ROOTS.get(split_tag(root.tag)):
        case "ubl":
            return root
        case None:
            raise AppError("EINVOICE_NOT_RECOGNISED", meta={"root": root.tag})
        case other:
            raise AppError("EINVOICE_FORMAT_UNSUPPORTED", meta={"format": other})
