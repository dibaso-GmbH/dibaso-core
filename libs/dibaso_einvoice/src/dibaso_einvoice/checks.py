"""Plausibility checks on the decoded invoice.

The checks follow the rules of EN 16931 and XRechnung 3.0 (rule IDs and formulas as in the
KoSIT Schematron, XRechnung 3.0.2): mandatory terms, German business rules (BR-DE-*), sums
(BR-CO-*), VAT category amounts and decimal places. They are a reading aid for the receiver
and do not replace the KoSIT validator: code lists, XML schema and many conditional rules are
not checked here.

Severity: error = the validator would reject the invoice; warning = the validator warns or the
decoder had to decide something; info = notice.

Code lists: TYPE_CODES BR-DE-17, VAT_CODES_NEEDING_SELLER_TAX_ID BR-DE-16, CREDIT_TRANSFER_CODES / CARD_CODES /
DIRECT_DEBIT_CODES BR-DE-23/24/25. CATEGORY_RULES maps a VAT category to its rule prefix and whether it is rated:
rated categories compare BR-x-08 (taxable amount) and BR-x-09 (tax = taxable amount x rate) per rate with tolerance 1,
the others need an exact taxable amount and a tax amount of 0. A missing account is no valid IBAN (xr:checkIBAN).
"""

import re
from collections.abc import Iterable
from decimal import ROUND_FLOOR, Decimal
from typing import Any

from .model import DecoderInfo, Finding, Invoice, InvoiceLine

XR_CIUS_ID = "urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0"
XR_EXTENSION_ID = XR_CIUS_ID + "#conformant#urn:xeinkauf.de:kosit:extension:xrechnung_3.0"
XR_CVD_ID = XR_CIUS_ID + "#compliant#urn:xeinkauf.de:kosit:xrechnung:cvd_0.9"
XR_IDS = (XR_CIUS_ID, XR_EXTENSION_ID, XR_CVD_ID)

TYPE_CODES = ("326", "380", "384", "389", "381", "875", "876", "877")
VAT_CODES_NEEDING_SELLER_TAX_ID = ("S", "Z", "E", "AE", "K", "G", "L", "M")
CREDIT_TRANSFER_CODES = ("30", "58")
CARD_CODES = ("48", "54", "55")
DIRECT_DEBIT_CODES = ("59",)

CATEGORY_RULES = {
    "S": ("BR-S", True),
    "L": ("BR-AF", True),
    "M": ("BR-AG", True),
    "Z": ("BR-Z", False),
    "E": ("BR-E", False),
    "AE": ("BR-AE", False),
    "K": ("BR-IC", False),
    "G": ("BR-G", False),
    "O": ("BR-O", False),
}

_IBAN = re.compile(r"^[A-Z]{2}[0-9]{2}[a-zA-Z0-9]{0,30}$")
_EMAIL = re.compile(r"^[^@\s]+@([^@.\s]+\.)+[^@.\s]+$")
_PHONE = re.compile(r".*([0-9].*){3,}.*")

ZERO = Decimal(0)
ONE = Decimal(1)
HALF = Decimal("0.5")


def xround(value: Decimal) -> Decimal:
    """XPath round(value * 100) div 100 (halves round towards positive infinity)."""
    return (value * 100 + HALF).to_integral_value(rounding=ROUND_FLOOR).scaleb(-2)


def xround0(value: Decimal) -> Decimal:
    """XPath round(value)."""
    return (value + HALF).to_integral_value(rounding=ROUND_FLOOR)


def iban_ok(value: str | None) -> bool:
    """xr:checkIBAN of the KoSIT Schematron: pattern and ISO 7064 mod 97."""
    iban = re.sub(r"\s", "", value or "")
    if not _IBAN.match(iban):
        return False
    rearranged = iban[4:] + iban[:2].upper() + iban[2:4]
    digits = "".join(str(ord(ch) - 55) if ch.isalpha() else ch for ch in rearranged.upper())
    return int(digits) % 97 == 1


def _get(obj: Any, path: str) -> Any:
    for name in path.split("."):
        if obj is None:
            return None
        obj = getattr(obj, name)
    return obj


def _fmt(value: Decimal | None) -> str:
    return "–" if value is None else format(value, "f")


def _decimals(value: Decimal) -> int:
    exponent = value.as_tuple().exponent
    return -exponent if isinstance(exponent, int) and exponent < 0 else 0


class _Checks:
    def __init__(self, invoice: Invoice, info: DecoderInfo):
        self.inv = invoice
        self.info = info
        self.findings: list[Finding] = []

    def add(self, severity: str, rule: str, message: str, bt: str | None = None) -> None:
        self.findings.append(Finding(severity=severity, rule=rule, bt=bt, message=message))

    def missing(self, rule: str, bt: str, what: str, severity: str = "error") -> None:
        self.add(severity, rule, f"Pflichtangabe fehlt: {what} ({bt}).", bt)

    def require(self, path: str, rule: str, bt: str, what: str, obj: Any = None) -> None:
        value = _get(self.inv if obj is None else obj, path)
        if value is None or value == [] or (isinstance(value, str) and not value.strip()):
            self.missing(rule, bt, what)

    def specification(self) -> None:
        spec = _get(self.inv, "process_control.specification_identifier")
        if spec and spec not in XR_IDS:
            self.add(
                "warning",
                "BR-DE-21",
                f"Spezifikationskennung '{spec}' ist keine Kennung für XRechnung 3.0. Die Rechnung wurde "
                "trotzdem gelesen; die Prüfungen gelten für XRechnung 3.0.",
                "BT-24",
            )

    def mandatory(self) -> None:
        r = self.require
        r("process_control.specification_identifier", "BR-01", "BT-24", "Spezifikationskennung")
        r(
            "process_control.business_process_type",
            "PEPPOL-EN16931-R001",
            "BT-23",
            "Geschäftsprozesstyp",
        )
        r("invoice_number", "BR-02", "BT-1", "Rechnungsnummer")
        r("issue_date", "BR-03", "BT-2", "Rechnungsdatum")
        r("type_code", "BR-04", "BT-3", "Code für den Rechnungstyp")
        r("currency_code", "BR-05", "BT-5", "Code für die Rechnungswährung")
        r(
            "buyer_reference",
            "BR-DE-15",
            "BT-10",
            "Käuferreferenz (Leitweg-ID bei öffentlichen Auftraggebern)",
        )

        r("seller.name", "BR-06", "BT-27", "Name des Verkäufers")
        r(
            "seller.electronic_address",
            "PEPPOL-EN16931-R020",
            "BT-34",
            "Elektronische Adresse des Verkäufers",
        )
        if _get(self.inv, "seller.postal_address") is None:
            self.missing("BR-08", "BG-5", "Postanschrift des Verkäufers")
        else:
            r("seller.postal_address.city", "BR-DE-3", "BT-37", "Stadt des Verkäufers")
            r("seller.postal_address.post_code", "BR-DE-4", "BT-38", "Postleitzahl des Verkäufers")
            r("seller.postal_address.country_code", "BR-09", "BT-40", "Ländercode des Verkäufers")
        if _get(self.inv, "seller.contact") is None:
            self.missing("BR-DE-2", "BG-6", "Kontaktinformationen des Verkäufers")
        else:
            r("seller.contact.contact_point", "BR-DE-5", "BT-41", "Kontaktstelle des Verkäufers")
            r("seller.contact.telephone", "BR-DE-6", "BT-42", "Telefonnummer des Verkäufers")
            r("seller.contact.email", "BR-DE-7", "BT-43", "E-Mail-Adresse des Verkäufers")
            phone = _get(self.inv, "seller.contact.telephone")
            if phone and not _PHONE.match(" ".join(phone.split())):
                self.add(
                    "warning",
                    "BR-DE-27",
                    f"Die Telefonnummer des Verkäufers soll mindestens drei Ziffern enthalten: '{phone}'.",
                    "BT-42",
                )
            email = _get(self.inv, "seller.contact.email")
            if email and not _EMAIL.match(" ".join(email.split())):
                self.add(
                    "warning",
                    "BR-DE-28",
                    f"Die E-Mail-Adresse des Verkäufers ist nicht plausibel: '{email}'.",
                    "BT-43",
                )
        for ident, bt, rule in (
            (_get(self.inv, "seller.electronic_address"), "BT-34", "BR-62"),
            (_get(self.inv, "buyer.electronic_address"), "BT-49", "BR-63"),
        ):
            if ident is not None and not ident.scheme_id:
                self.add(
                    "error",
                    rule,
                    f"Die elektronische Adresse '{ident.value}' hat keine Kennung des Schemas (schemeID).",
                    bt,
                )

        r("buyer.name", "BR-07", "BT-44", "Name des Käufers")
        r(
            "buyer.electronic_address",
            "PEPPOL-EN16931-R010",
            "BT-49",
            "Elektronische Adresse des Käufers",
        )
        if _get(self.inv, "buyer.postal_address") is None:
            self.missing("BR-10", "BG-8", "Postanschrift des Käufers")
        else:
            r("buyer.postal_address.city", "BR-DE-8", "BT-52", "Stadt des Käufers")
            r("buyer.postal_address.post_code", "BR-DE-9", "BT-53", "Postleitzahl des Käufers")
            r("buyer.postal_address.country_code", "BR-11", "BT-55", "Ländercode des Käufers")

        if self.inv.payee is not None:
            r("payee.name", "BR-17", "BT-59", "Name des Zahlungsempfängers")
        rep = self.inv.seller_tax_representative
        if rep is not None:
            r("seller_tax_representative.name", "BR-18", "BT-62", "Name des Steuervertreters")
            r(
                "seller_tax_representative.vat_identifier",
                "BR-56",
                "BT-63",
                "USt-IdNr. des Steuervertreters",
            )
            if rep.postal_address is None:
                self.missing("BR-19", "BG-12", "Postanschrift des Steuervertreters")
            else:
                r(
                    "seller_tax_representative.postal_address.country_code",
                    "BR-20",
                    "BT-69",
                    "Ländercode des Steuervertreters",
                )
        address = _get(self.inv, "delivery.deliver_to_address")
        if address is not None:
            r("delivery.deliver_to_address.city", "BR-DE-10", "BT-77", "Stadt der Lieferanschrift")
            r(
                "delivery.deliver_to_address.post_code",
                "BR-DE-11",
                "BT-78",
                "Postleitzahl der Lieferanschrift",
            )
            r(
                "delivery.deliver_to_address.country_code",
                "BR-57",
                "BT-80",
                "Ländercode der Lieferanschrift",
            )

        if self.inv.totals is None:
            self.missing("BR-12", "BG-22", "Gesamtbeträge der Rechnung")
        else:
            r(
                "totals.sum_of_invoice_line_net_amount",
                "BR-12",
                "BT-106",
                "Summe der Nettobeträge aller Positionen",
            )
            r(
                "totals.invoice_total_amount_without_vat",
                "BR-13",
                "BT-109",
                "Gesamtbetrag ohne Umsatzsteuer",
            )
            r(
                "totals.invoice_total_amount_with_vat",
                "BR-14",
                "BT-112",
                "Gesamtbetrag einschließlich Umsatzsteuer",
            )
            r("totals.amount_due_for_payment", "BR-15", "BT-115", "Fälliger Zahlungsbetrag")
        if (
            self.inv.vat_accounting_currency_code
            and _get(self.inv, "totals.invoice_total_vat_amount_in_accounting_currency") is None
        ):
            self.missing("BR-53", "BT-111", "Umsatzsteuer-Gesamtbetrag in Buchungswährung")
        if not self.inv.lines:
            self.missing("BR-16", "BG-25", "mindestens eine Rechnungsposition")
        if not self.inv.vat_breakdown:
            self.missing("BR-CO-18", "BG-23", "mindestens eine Aufschlüsselung der Umsatzsteuer")
        self.period_order(
            _get(self.inv, "delivery.invoicing_period"), "BR-29", "BT-73/BT-74", "Rechnungszeitraum"
        )
        if self.inv.vat_point_date and self.inv.vat_point_date_code:
            self.add(
                "error",
                "BR-CO-03",
                "Abrechnungsdatum der Umsatzsteuer (BT-7) und Code dafür (BT-8) dürfen nicht beide angegeben sein.",
                "BT-7/BT-8",
            )

        for ref in self.inv.preceding_invoice_references:
            if not ref.reference:
                self.missing("BR-55", "BT-25", "Referenz auf die vorausgegangene Rechnung")
        for doc in self.inv.supporting_documents:
            if not doc.reference:
                self.missing("BR-52", "BT-122", "Kennung der rechnungsbegründenden Unterlage")
        for vat in self.inv.vat_breakdown:
            label = f"Umsatzsteuerkategorie {vat.category_code or '?'}"
            if vat.taxable_amount is None:
                self.missing("BR-45", "BT-116", f"Steuerbasisbetrag ({label})")
            if vat.tax_amount is None:
                self.missing("BR-46", "BT-117", f"Steuerbetrag ({label})")
            if not vat.category_code:
                self.missing("BR-47", "BT-118", "Code der Umsatzsteuerkategorie")
            if vat.rate is None:
                self.missing("BR-DE-14", "BT-119", f"Umsatzsteuersatz ({label})")
        for ac in self.inv.document_level_allowances:
            if ac.amount is None:
                self.missing("BR-31", "BT-92", "Betrag des Abschlags auf Dokumentenebene")
            if not ac.vat_category_code:
                self.missing(
                    "BR-32", "BT-95", "Umsatzsteuerkategorie des Abschlags auf Dokumentenebene"
                )
            if not ac.reason and not ac.reason_code:
                self.missing(
                    "BR-33",
                    "BT-97/BT-98",
                    "Grund oder Code für den Grund des Abschlags auf Dokumentenebene",
                )
        for ac in self.inv.document_level_charges:
            if ac.amount is None:
                self.missing("BR-36", "BT-99", "Betrag des Zuschlags auf Dokumentenebene")
            if not ac.vat_category_code:
                self.missing(
                    "BR-37", "BT-102", "Umsatzsteuerkategorie des Zuschlags auf Dokumentenebene"
                )
            if not ac.reason and not ac.reason_code:
                self.missing(
                    "BR-38",
                    "BT-104/BT-105",
                    "Grund oder Code für den Grund des Zuschlags auf Dokumentenebene",
                )
        for line in self.inv.lines:
            self.line_mandatory(line)

    def period_order(self, period, rule: str, bt: str, what: str) -> None:
        if (
            period is not None
            and period.start_date
            and period.end_date
            and period.end_date < period.start_date
        ):
            self.add(
                "error",
                rule,
                f"{what}: Enddatum {period.end_date} liegt vor dem Anfangsdatum {period.start_date}.",
                bt,
            )

    def line_mandatory(self, line: InvoiceLine) -> None:
        name = f"Position {line.identifier or '?'}"
        checks = (
            (line.identifier, "BR-21", "BT-126", "Kennung der Rechnungsposition"),
            (line.invoiced_quantity, "BR-22", "BT-129", f"Menge ({name})"),
            (line.invoiced_quantity_unit_code, "BR-23", "BT-130", f"Einheit der Menge ({name})"),
            (line.net_amount, "BR-24", "BT-131", f"Nettobetrag ({name})"),
            (_get(line, "item.name"), "BR-25", "BT-153", f"Artikelname ({name})"),
            (_get(line, "price_details.item_net_price"), "BR-26", "BT-146", f"Nettopreis ({name})"),
            (
                _get(line, "vat.category_code"),
                "BR-CO-04",
                "BT-151",
                f"Umsatzsteuerkategorie ({name})",
            ),
        )
        for value, rule, bt, what in checks:
            if value is None or value == "":
                self.missing(rule, bt, what)
        for ac in line.allowances:
            if ac.amount is None:
                self.missing("BR-41", "BT-136", f"Betrag des Abschlags ({name})")
            if not ac.reason and not ac.reason_code:
                self.missing(
                    "BR-42",
                    "BT-139/BT-140",
                    f"Grund oder Code für den Grund des Abschlags ({name})",
                )
        for ac in line.charges:
            if ac.amount is None:
                self.missing("BR-43", "BT-141", f"Betrag des Zuschlags ({name})")
            if not ac.reason and not ac.reason_code:
                self.missing(
                    "BR-44",
                    "BT-144/BT-145",
                    f"Grund oder Code für den Grund des Zuschlags ({name})",
                )
        self.period_order(line.period, "BR-30", "BT-134/BT-135", f"Rechnungszeitraum der {name}")
        item = line.item
        if item is not None:
            for attribute in item.attributes:
                if not attribute.name or not attribute.value:
                    self.missing(
                        "BR-54", "BT-160/BT-161", f"Name und Wert des Artikelattributs ({name})"
                    )
            if item.standard_identifier is not None and not item.standard_identifier.scheme_id:
                self.add(
                    "error",
                    "BR-64",
                    f"Die Artikelkennung '{item.standard_identifier.value}' hat keine Kennung des Schemas ({name}).",
                    "BT-157",
                )
            for classification in item.classification_identifiers:
                if not classification.scheme_id:
                    self.add(
                        "error",
                        "BR-65",
                        f"Die Artikelklassifizierung '{classification.value}' hat keine Kennung des Schemas ({name}).",
                        "BT-158",
                    )
        net_price = _get(line, "price_details.item_net_price")
        if net_price is not None and net_price < 0:
            self.add(
                "error",
                "BR-27",
                f"Der Nettopreis ist negativ ({name}: {_fmt(net_price)}).",
                "BT-146",
            )
        gross = _get(line, "price_details.item_gross_price")
        if gross is not None and gross < 0:
            self.add(
                "error", "BR-28", f"Der Bruttopreis ist negativ ({name}: {_fmt(gross)}).", "BT-148"
            )

    def german_rules(self) -> None:
        inv = self.inv
        if inv.type_code and inv.type_code not in TYPE_CODES:
            self.add(
                "warning",
                "BR-DE-17",
                f"Rechnungstyp {inv.type_code} ist für XRechnung nicht vorgesehen (erlaubt: {', '.join(TYPE_CODES)}).",
                "BT-3",
            )
        if inv.type_code == "384" and not inv.preceding_invoice_references:
            self.add(
                "warning",
                "BR-DE-26",
                "Korrigierte Rechnung (384) ohne Rechnungsreferenz auf die vorausgegangene Rechnung (BG-3).",
                "BG-3",
            )

        codes = [
            ac.vat_category_code
            for ac in inv.document_level_allowances + inv.document_level_charges
        ]
        codes += [_get(line, "vat.category_code") for line in inv.lines]
        if any(code in VAT_CODES_NEEDING_SELLER_TAX_ID for code in codes) and not (
            _get(inv, "seller.vat_identifier")
            or _get(inv, "seller.tax_registration_identifier")
            or inv.seller_tax_representative is not None
        ):
            self.add(
                "error",
                "BR-DE-16",
                "Weder USt-IdNr. (BT-31) noch Steuernummer (BT-32) des Verkäufers noch ein Steuervertreter (BG-11) angegeben.",
                "BT-31/BT-32",
            )

        pi = inv.payment_instructions
        has_mandate = bool(
            pi
            and pi.direct_debit
            and (pi.direct_debit.mandate_reference or pi.direct_debit.debited_account_identifier)
        )
        if pi is None or not (
            pi.payment_means_type_code
            or pi.payment_means_text
            or pi.remittance_information
            or pi.credit_transfers
            or pi.payment_card
            or has_mandate
        ):
            self.missing("BR-DE-1", "BG-16", "Zahlungsanweisungen")
        else:
            code = pi.payment_means_type_code
            if not code:
                self.missing("BR-49", "BT-81", "Code für die Zahlungsart")
            for transfer in pi.credit_transfers:
                if not transfer.account_identifier:
                    self.missing("BR-50", "BT-84", "Kennung des Zahlungskontos")
            pan = _get(pi, "payment_card.primary_account_number")
            if pan and len(" ".join(pan.split())) > 10:
                self.add(
                    "warning",
                    "BR-51",
                    "Die Kartennummer soll höchstens die ersten 6 und letzten 4 Stellen enthalten.",
                    "BT-87",
                )
            if code in CREDIT_TRANSFER_CODES and not any(
                t.account_identifier for t in pi.credit_transfers
            ):
                self.missing(
                    "BR-61",
                    "BT-84",
                    f"Kennung des Zahlungskontos bei Zahlungsart {code} (Überweisung)",
                )
            if code in CREDIT_TRANSFER_CODES:
                if not pi.credit_transfers:
                    self.add(
                        "error",
                        "BR-DE-23-a",
                        f"Zahlungsart {code} (Überweisung) ohne Angaben zur Überweisung (BG-17).",
                        "BG-17",
                    )
                if pi.payment_card or has_mandate:
                    self.add(
                        "error",
                        "BR-DE-23-b",
                        f"Zahlungsart {code} (Überweisung) darf keine Karten- oder Lastschriftangaben enthalten.",
                        "BG-18/BG-19",
                    )
            if code in CARD_CODES:
                if not pi.payment_card:
                    self.add(
                        "error",
                        "BR-DE-24-a",
                        f"Zahlungsart {code} (Karte) ohne Informationen zur Zahlungskarte (BG-18).",
                        "BG-18",
                    )
                if pi.credit_transfers or has_mandate:
                    self.add(
                        "error",
                        "BR-DE-24-b",
                        f"Zahlungsart {code} (Karte) darf keine Überweisungs- oder Lastschriftangaben enthalten.",
                        "BG-17/BG-19",
                    )
            if code in DIRECT_DEBIT_CODES:
                if not has_mandate:
                    self.add(
                        "error",
                        "BR-DE-25-a",
                        "Zahlungsart 59 (Lastschrift) ohne Angaben zur Lastschrift (BG-19).",
                        "BG-19",
                    )
                if pi.credit_transfers or pi.payment_card:
                    self.add(
                        "error",
                        "BR-DE-25-b",
                        "Zahlungsart 59 (Lastschrift) darf keine Überweisungs- oder Kartenangaben enthalten.",
                        "BG-17/BG-18",
                    )
            if code == "58":
                for account in [t.account_identifier for t in pi.credit_transfers] or [None]:
                    if not iban_ok(account):
                        self.add(
                            "warning",
                            "BR-DE-19",
                            f"Die Kennung des Zahlungskontos ist keine gültige IBAN: '{account or ''}'.",
                            "BT-84",
                        )
            if code == "59":
                debited = pi.direct_debit.debited_account_identifier if pi.direct_debit else None
                if not iban_ok(debited):
                    self.add(
                        "warning",
                        "BR-DE-20",
                        f"Das zu belastende Konto ist keine gültige IBAN: '{debited or ''}'.",
                        "BT-91",
                    )
            if has_mandate:
                dd = pi.direct_debit
                if not dd.creditor_identifier:
                    self.missing("BR-DE-30", "BT-90", "Gläubiger-ID bei Lastschrift")
                if not dd.debited_account_identifier:
                    self.missing(
                        "BR-DE-31", "BT-91", "Kennung des zu belastenden Kontos bei Lastschrift"
                    )

        names = [_get(doc, "attached_document.filename") for doc in inv.supporting_documents]
        names = [n for n in names if n]
        duplicates = sorted({n for n in names if names.count(n) > 1})
        if duplicates:
            self.add(
                "error",
                "BR-DE-22",
                "Dateinamen von Anhängen sind nicht eindeutig: " + ", ".join(duplicates) + ".",
                "BT-125",
            )

        if not (
            _get(inv, "delivery.actual_delivery_date")
            or _get(inv, "delivery.invoicing_period")
            or (inv.lines and all(line.period is not None for line in inv.lines))
        ):
            self.add(
                "info",
                "BR-DE-TMP-32",
                "Kein Liefer-/Leistungsdatum: weder tatsächliches Lieferdatum (BT-72) noch Rechnungszeitraum (BG-14) "
                "noch in jeder Position ein Rechnungszeitraum (BG-26).",
                "BT-72/BG-14/BG-26",
            )

    def sums(self) -> None:
        inv, t = self.inv, self.inv.totals
        if t is None:
            return
        line_amounts = [line.net_amount for line in inv.lines if line.net_amount is not None]
        if t.sum_of_invoice_line_net_amount is not None:
            expected = xround(sum(line_amounts, ZERO))
            if t.sum_of_invoice_line_net_amount != expected:
                self.add(
                    "error",
                    "BR-CO-10",
                    f"Summe der Positionen (BT-106) {_fmt(t.sum_of_invoice_line_net_amount)} ≠ Summe der Nettobeträge "
                    f"der Positionen (BT-131) {_fmt(expected)}.",
                    "BT-106",
                )

        for rule, bt, total, items, what in (
            (
                "BR-CO-11",
                "BT-107",
                t.sum_of_allowances_on_document_level,
                inv.document_level_allowances,
                "Abschläge",
            ),
            (
                "BR-CO-12",
                "BT-108",
                t.sum_of_charges_on_document_level,
                inv.document_level_charges,
                "Zuschläge",
            ),
        ):
            amounts = [ac.amount for ac in items if ac.amount is not None]
            if total is not None:
                expected = xround(sum(amounts, ZERO))
                if total != expected:
                    self.add(
                        "error",
                        rule,
                        f"Summe der {what} auf Dokumentenebene ({bt}) {_fmt(total)} ≠ Summe der einzelnen {what} {_fmt(expected)}.",
                        bt,
                    )
            elif items:
                self.add(
                    "error",
                    rule,
                    f"{what} auf Dokumentenebene vorhanden, aber keine Summe ({bt}).",
                    bt,
                )

        base, allowances, charges = (
            t.sum_of_invoice_line_net_amount,
            t.sum_of_allowances_on_document_level,
            t.sum_of_charges_on_document_level,
        )
        if t.invoice_total_amount_without_vat is not None and base is not None:
            if allowances is None and charges is None:
                expected = base
            else:
                expected = xround(base + (charges or ZERO) - (allowances or ZERO))
            if t.invoice_total_amount_without_vat != expected:
                self.add(
                    "error",
                    "BR-CO-13",
                    f"Gesamtbetrag ohne Umsatzsteuer (BT-109) {_fmt(t.invoice_total_amount_without_vat)} ≠ BT-106 − BT-107 + BT-108 = {_fmt(expected)}.",
                    "BT-109",
                )

        subtotal_tax = [vat.tax_amount for vat in inv.vat_breakdown if vat.tax_amount is not None]
        if t.invoice_total_vat_amount is not None and subtotal_tax:
            expected = xround(sum(subtotal_tax, ZERO))
            if t.invoice_total_vat_amount != expected:
                self.add(
                    "error",
                    "BR-CO-14",
                    f"Umsatzsteuer-Gesamtbetrag (BT-110) {_fmt(t.invoice_total_vat_amount)} ≠ Summe der Steuerbeträge (BT-117) {_fmt(expected)}.",
                    "BT-110",
                )

        if (
            t.invoice_total_amount_with_vat is not None
            and t.invoice_total_amount_without_vat is not None
        ):
            if t.invoice_total_vat_amount is None:
                self.add(
                    "error",
                    "BR-CO-15",
                    "Umsatzsteuer-Gesamtbetrag in Rechnungswährung (BT-110) fehlt.",
                    "BT-110",
                )
            else:
                expected = xround(t.invoice_total_amount_without_vat + t.invoice_total_vat_amount)
                if t.invoice_total_amount_with_vat != expected:
                    self.add(
                        "error",
                        "BR-CO-15",
                        f"Gesamtbetrag einschließlich Umsatzsteuer (BT-112) {_fmt(t.invoice_total_amount_with_vat)} ≠ BT-109 + BT-110 = {_fmt(expected)}.",
                        "BT-112",
                    )

        due, gross = t.amount_due_for_payment, t.invoice_total_amount_with_vat
        if due is not None and gross is not None:
            paid, rounding = t.paid_amount, t.rounding_amount
            third = [p.amount for p in inv.third_party_payments if p.amount is not None]
            if inv.third_party_payments:
                ok = xround(due - (rounding or ZERO)) == xround(
                    gross - (paid or ZERO) + sum(third, ZERO)
                )
                rule, formula = "BR-DEX-09", "BT-112 − BT-113 + BT-114 + Σ BT-DEX-002"
                expected = xround(gross - (paid or ZERO) + (rounding or ZERO) + sum(third, ZERO))
            else:
                rule, formula = "BR-CO-16", "BT-112 − BT-113 + BT-114"
                if paid is not None and rounding is None:
                    ok = due == xround(gross - paid)
                elif paid is None and rounding is None:
                    ok = due == gross
                elif paid is not None:
                    ok = xround(due - rounding) == xround(gross - paid)
                else:
                    ok = xround(due - rounding) == gross
                expected = xround(gross - (paid or ZERO) + (rounding or ZERO))
            if not ok:
                self.add(
                    "error",
                    rule,
                    f"Fälliger Zahlungsbetrag (BT-115) {_fmt(due)} ≠ {formula} = {_fmt(expected)}.",
                    "BT-115",
                )

    def vat(self) -> None:
        inv = self.inv
        for vat in inv.vat_breakdown:
            label = f"Kategorie {vat.category_code or '?'} {_fmt(vat.rate)} %"
            if vat.taxable_amount is not None and vat.tax_amount is not None:
                if vat.rate is not None and xround0(vat.rate) != 0:
                    expected = xround(abs(vat.taxable_amount) * (vat.rate / 100))
                    ok = abs(vat.tax_amount) - ONE < expected < abs(vat.tax_amount) + ONE
                else:
                    expected = ZERO
                    ok = xround0(vat.tax_amount) == 0
                if not ok:
                    self.add(
                        "error",
                        "BR-CO-17",
                        f"Steuerbetrag (BT-117) {_fmt(vat.tax_amount)} ≠ Steuerbasisbetrag × Steuersatz, gerundet = {_fmt(expected)} ({label}).",
                        "BT-117",
                    )
            rule_info = CATEGORY_RULES.get(vat.category_code or "")
            if rule_info is None:
                continue
            prefix, per_rate = rule_info
            if vat.tax_amount is not None:
                if per_rate and vat.rate is not None and vat.taxable_amount is not None:
                    expected = xround(abs(vat.taxable_amount) * (vat.rate / 100))
                    if not abs(vat.tax_amount) - ONE < expected < abs(vat.tax_amount) + ONE:
                        self.add(
                            "error",
                            f"{prefix}-09",
                            f"Steuerbetrag (BT-117) {_fmt(vat.tax_amount)} ≠ Steuerbasisbetrag × Steuersatz = {_fmt(expected)} ({label}).",
                            "BT-117",
                        )
                elif not per_rate and vat.tax_amount != 0:
                    self.add(
                        "error",
                        f"{prefix}-09",
                        f"Steuerbetrag (BT-117) {_fmt(vat.tax_amount)} muss bei Kategorie {vat.category_code} 0 sein.",
                        "BT-117",
                    )
            if vat.taxable_amount is None:
                continue

            def matches(
                code: str | None,
                rate: Decimal | None,
                category=vat.category_code,
                rated=per_rate,
                vat_rate=vat.rate,
            ) -> bool:
                return code == category and (not rated or rate == vat_rate)

            expected = (
                sum(
                    (
                        line.net_amount
                        for line in inv.lines
                        if line.net_amount is not None
                        and matches(_get(line, "vat.category_code"), _get(line, "vat.rate"))
                    ),
                    ZERO,
                )
                + sum(
                    (
                        ac.amount
                        for ac in inv.document_level_charges
                        if ac.amount is not None and matches(ac.vat_category_code, ac.vat_rate)
                    ),
                    ZERO,
                )
                - sum(
                    (
                        ac.amount
                        for ac in inv.document_level_allowances
                        if ac.amount is not None and matches(ac.vat_category_code, ac.vat_rate)
                    ),
                    ZERO,
                )
            )
            ok = (
                (vat.taxable_amount - ONE < expected < vat.taxable_amount + ONE)
                if per_rate
                else vat.taxable_amount == expected
            )
            if not ok:
                self.add(
                    "error",
                    f"{prefix}-08",
                    f"Steuerbasisbetrag (BT-116) {_fmt(vat.taxable_amount)} ≠ Summe der Positionen, Zuschläge und Abschläge "
                    f"dieser Kategorie {_fmt(expected)} ({label}).",
                    "BT-116",
                )

    def lines(self) -> None:
        slack = Decimal("0.5") if self.inv.currency_code == "HUF" else Decimal("0.02")
        for line in self.inv.lines:
            name = f"Position {line.identifier or '?'}"
            price = line.price_details
            if (
                line.net_amount is not None
                and price is not None
                and price.item_net_price is not None
            ):
                quantity = line.invoiced_quantity if line.invoiced_quantity is not None else ONE
                base = (
                    price.item_price_base_quantity
                    if price.item_price_base_quantity not in (None, ZERO)
                    else ONE
                )
                allowances = xround(
                    sum((ac.amount for ac in line.allowances if ac.amount is not None), ZERO)
                )
                charges = xround(
                    sum((ac.amount for ac in line.charges if ac.amount is not None), ZERO)
                )
                expected = quantity * (price.item_net_price / base) + charges - allowances
                if not (
                    line.net_amount + slack >= expected and line.net_amount - slack <= expected
                ):
                    self.add(
                        "warning",
                        "PEPPOL-EN16931-R120",
                        f"Nettobetrag (BT-131) {_fmt(line.net_amount)} ≠ Menge × Preis / Basismenge + Zuschläge − Abschläge "
                        f"= {_fmt(xround(expected))} ({name}).",
                        "BT-131",
                    )
            if (
                price is not None
                and price.item_gross_price is not None
                and price.item_net_price is not None
                and price.item_net_price
                != price.item_gross_price - (price.item_price_discount or ZERO)
            ):
                self.add(
                    "error",
                    "PEPPOL-EN16931-R046",
                    f"Nettopreis (BT-146) {_fmt(price.item_net_price)} ≠ Bruttopreis − Rabatt "
                    f"= {_fmt(price.item_gross_price - (price.item_price_discount or ZERO))} ({name}).",
                    "BT-146",
                )
        self.sub_lines(self.inv.lines)

    def sub_lines(self, lines: Iterable[InvoiceLine]) -> None:
        for line in lines:
            if line.sub_lines:
                total = sum(
                    (sub.net_amount for sub in line.sub_lines if sub.net_amount is not None), ZERO
                )
                if line.net_amount is not None and line.net_amount != total:
                    self.add(
                        "warning",
                        "BR-DEX-02",
                        f"Nettobetrag (BT-131) {_fmt(line.net_amount)} der Position {line.identifier or '?'} ≠ Summe der "
                        f"Unterpositionen {_fmt(total)}.",
                        "BT-131",
                    )
                self.sub_lines(line.sub_lines)

    def decimals(self) -> None:
        inv, t = self.inv, self.inv.totals
        values: list[tuple[str, str, Decimal | None]] = []
        for ac in inv.document_level_allowances:
            values += [("BR-DEC-01", "BT-92", ac.amount), ("BR-DEC-02", "BT-93", ac.base_amount)]
        for ac in inv.document_level_charges:
            values += [("BR-DEC-05", "BT-99", ac.amount), ("BR-DEC-06", "BT-100", ac.base_amount)]
        if t is not None:
            values += [
                ("BR-DEC-09", "BT-106", t.sum_of_invoice_line_net_amount),
                ("BR-DEC-10", "BT-107", t.sum_of_allowances_on_document_level),
                ("BR-DEC-11", "BT-108", t.sum_of_charges_on_document_level),
                ("BR-DEC-12", "BT-109", t.invoice_total_amount_without_vat),
                ("BR-DEC-13", "BT-110", t.invoice_total_vat_amount),
                ("BR-DEC-14", "BT-112", t.invoice_total_amount_with_vat),
                ("BR-DEC-15", "BT-111", t.invoice_total_vat_amount_in_accounting_currency),
                ("BR-DEC-16", "BT-113", t.paid_amount),
                ("BR-DEC-17", "BT-114", t.rounding_amount),
                ("BR-DEC-18", "BT-115", t.amount_due_for_payment),
            ]
        for vat in inv.vat_breakdown:
            values += [
                ("BR-DEC-19", "BT-116", vat.taxable_amount),
                ("BR-DEC-20", "BT-117", vat.tax_amount),
            ]
        for line in inv.lines:
            values.append(("BR-DEC-23", "BT-131", line.net_amount))
            for ac in line.allowances:
                values += [
                    ("BR-DEC-24", "BT-136", ac.amount),
                    ("BR-DEC-25", "BT-137", ac.base_amount),
                ]
            for ac in line.charges:
                values += [
                    ("BR-DEC-27", "BT-141", ac.amount),
                    ("BR-DEC-28", "BT-142", ac.base_amount),
                ]
        for payment in inv.third_party_payments:
            values.append(("BR-DEX-13", "BT-DEX-002", payment.amount))
        for rule, bt, value in values:
            if value is not None and _decimals(value) > 2:
                self.add(
                    "error", rule, f"{bt} hat mehr als zwei Nachkommastellen: {_fmt(value)}.", bt
                )


def run_checks(invoice: Invoice, info: DecoderInfo) -> list[Finding]:
    checks = _Checks(invoice, info)
    checks.specification()
    checks.mandatory()
    checks.german_rules()
    checks.sums()
    checks.vat()
    checks.lines()
    checks.decimals()
    return checks.findings
