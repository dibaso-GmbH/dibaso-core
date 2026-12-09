"""BT-20 Zahlungsbedingungen: Skonto lines in the XRechnung syntax (BR-DE-18).

XRechnung 3.0: every line of the first payment terms note that starts with '#' must have the
form  #SKONTO#TAGE=n#PROZENT=p.pp#  or  #SKONTO#TAGE=n#PROZENT=p.pp#BASISBETRAG=b.bb#
(PROZENT and BASISBETRAG with exactly two decimals, BASISBETRAG may be negative), and the last
of these lines must be followed by a line break. The decoder reads non-conforming #SKONTO#
lines as far as possible and reports them.

The Skonto line pattern is $XR-SKONTO-REGEX of the KoSIT Schematron (XRechnung 3.0.2), applied per line.
"""

import re
from collections.abc import Iterable
from decimal import Decimal

from .model import CashDiscount, Finding, PaymentTerms

SKONTO_RE = re.compile(
    r"^#(SKONTO)#TAGE=([0-9]+)#PROZENT=([0-9]+\.[0-9]{2})(#BASISBETRAG=(-?[0-9]+\.[0-9]{2}))?#$"
)
_LENIENT_RE = re.compile(r"^#SKONTO#(.*?)#?$", re.IGNORECASE)
_STRUCTURED_SPAN = re.compile(r"#[^\r\n]+#")
_NUMBER = re.compile(r"^-?\d+([.,]\d+)?$")

FORMAT_HINT = "#SKONTO#TAGE=n#PROZENT=p.pp# (optional BASISBETRAG=b.bb#)"


def _normalize_space(value: str) -> str:
    return " ".join(value.split())


def _lenient(line: str) -> CashDiscount | None:
    """Best-effort reading of a #SKONTO# line that does not follow the exact format."""
    match = _LENIENT_RE.match(line)
    if not match:
        return None
    values: dict[str, str] = {}
    for part in match.group(1).split("#"):
        key, sep, value = part.partition("=")
        if sep:
            values[key.strip().upper()] = value.strip()
    days = values.get("TAGE")
    percent = values.get("PROZENT")
    base = values.get("BASISBETRAG")
    if days is None or not days.isdigit() or percent is None or not _NUMBER.match(percent):
        return None
    if base is not None and not _NUMBER.match(base):
        base = None
    return CashDiscount(
        days=int(days),
        percent=Decimal(percent.replace(",", ".")),
        base_amount=Decimal(base.replace(",", ".")) if base else None,
        raw=line,
    )


def parse_payment_terms(
    raw: str, extra_notes: Iterable[str] = ()
) -> tuple[PaymentTerms, list[Finding]]:
    findings: list[Finding] = []
    discounts: list[CashDiscount] = []
    free_text: list[str] = []
    has_structured = False
    for line in re.split(r"\r?\n", raw):
        normalized = _normalize_space(line)
        if not normalized:
            continue
        if not normalized.startswith("#"):
            free_text.append(line.strip())
            continue
        has_structured = True
        match = SKONTO_RE.match(normalized)
        if match:
            discounts.append(
                CashDiscount(
                    days=int(match.group(2)),
                    percent=Decimal(match.group(3)),
                    base_amount=Decimal(match.group(5)) if match.group(5) else None,
                    raw=line.strip(),
                )
            )
            continue
        lenient = _lenient(normalized)
        if lenient:
            discounts.append(lenient)
            message = (
                f"Skonto-Zeile entspricht nicht dem XRechnung-Format {FORMAT_HINT}: '{normalized}'. "
                "Die Werte wurden trotzdem übernommen."
            )
        else:
            free_text.append(line.strip())
            message = (
                f"Zeile in den Zahlungsbedingungen beginnt mit '#', ist aber keine Skonto-Zeile im "
                f"XRechnung-Format {FORMAT_HINT}: '{normalized}'."
            )
        findings.append(Finding(severity="error", rule="BR-DE-18", bt="BT-20", message=message))

    if has_structured:
        spans = list(_STRUCTURED_SPAN.finditer(raw))
        rest = raw[spans[-1].end() :] if spans else raw
        if not re.match(r"\s*\n", rest):
            findings.append(
                Finding(
                    severity="error",
                    rule="BR-DE-18",
                    bt="BT-20",
                    message="Die letzte Skonto-Zeile der Zahlungsbedingungen muss mit einem Zeilenumbruch abgeschlossen sein.",
                )
            )

    extra = [note.strip() for note in extra_notes if note and note.strip()]
    if extra:
        free_text.extend(extra)
        findings.append(
            Finding(
                severity="warning",
                rule="DEC-PAYMENT-TERMS",
                bt="BT-20",
                message=f"{len(extra) + 1} Zahlungsbedingungen (cac:PaymentTerms/cbc:Note) angegeben; "
                "EN 16931 sieht eine vor. Die weiteren stehen unter free_text, Skonto-Zeilen "
                "werden nur in der ersten ausgewertet.",
            )
        )
    return PaymentTerms(
        note=raw.strip() or None, cash_discounts=discounts, free_text=free_text
    ), findings
