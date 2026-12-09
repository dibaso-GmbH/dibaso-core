"""Reader for XRechnung in UBL 2.1 syntax (Invoice and CreditNote).

Mapping as in EN 16931-3-2 (UBL binding) and the XRechnung 3.0 specification incl. extension.
Every element the reader takes over is marked as used; elements that remain unused at the end
are reported as findings (DEC-UNMAPPED), so nothing from the invoice disappears silently.

AdditionalDocumentReference type codes with a meaning: 130 = BT-18 invoiced object, 50 = BT-11 project
reference in a credit note. cbc:NetworkID of a card is UBL-mandatory without an EN 16931 term.
"""

import base64
import binascii
import re
import xml.etree.ElementTree as ET
from collections.abc import Iterable
from datetime import date
from decimal import Decimal, InvalidOperation

from . import model as m
from .detect import NS_UBL_CREDITNOTE, NS_UBL_INVOICE, split_tag
from .payment_terms import parse_payment_terms

CAC = "urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2"
CBC = "urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2"
EXT = "urn:oasis:names:specification:ubl:schema:xsd:CommonExtensionComponents-2"
PREFIX = {CAC: "cac", CBC: "cbc", EXT: "ext", NS_UBL_INVOICE: "ubl", NS_UBL_CREDITNOTE: "cn"}

_DECIMAL = re.compile(r"^[+-]?(\d+(\.\d*)?|\.\d+)$")
_DATE = re.compile(r"^(\d{4}-\d{2}-\d{2})(Z|[+-]\d{2}:\d{2})?$")
_NOTE_CODE = re.compile(r"^#([A-Z]{3})#(.*)$", re.DOTALL)

_DOCTYPE_OBJECT = "130"
_DOCTYPE_PROJECT = "50"


def _q(path: str) -> str:
    """'cac:Party/cbc:Name' -> ElementTree path with namespace URIs."""
    out = []
    for step in path.split("/"):
        prefix, _, local = step.partition(":")
        ns = {"cac": CAC, "cbc": CBC, "ext": EXT}[prefix]
        out.append(f"{{{ns}}}{local}")
    return "/".join(out)


class UblReader:
    def __init__(self, root: ET.Element):
        self.root = root
        ns, local = split_tag(root.tag)
        self.kind = "CreditNote" if local == "CreditNote" else "Invoice"
        self.line_tag = "cac:CreditNoteLine" if self.kind == "CreditNote" else "cac:InvoiceLine"
        self.sub_line_tag = (
            "cac:SubCreditNoteLine" if self.kind == "CreditNote" else "cac:SubInvoiceLine"
        )
        self.quantity_tag = (
            "cbc:CreditedQuantity" if self.kind == "CreditNote" else "cbc:InvoicedQuantity"
        )
        self.used: set[ET.Element] = set()
        self.findings: list[m.Finding] = []
        self.currency: str | None = None
        self.tax_currency: str | None = None
        self._parents = {child: parent for parent in root.iter() for child in parent}

    def finding(self, severity: str, rule: str, message: str, bt: str | None = None) -> None:
        self.findings.append(m.Finding(severity=severity, rule=rule, bt=bt, message=message))

    def path_of(self, el: ET.Element) -> str:
        parts = []
        while el is not None:
            ns, local = split_tag(el.tag)
            parts.append(f"{PREFIX.get(ns, ns)}:{local}" if ns else local)
            el = self._parents.get(el)
        return "/" + "/".join(reversed(parts))

    def use(self, el: ET.Element | None) -> ET.Element | None:
        if el is not None:
            self.used.add(el)
        return el

    def find(self, el: ET.Element | None, path: str) -> ET.Element | None:
        return None if el is None else el.find(_q(path))

    def findall(self, el: ET.Element | None, path: str) -> list[ET.Element]:
        return [] if el is None else el.findall(_q(path))

    def text(self, el: ET.Element | None, path: str | None = None) -> str | None:
        node = el if path is None else self.find(el, path)
        if node is None:
            return None
        self.use(node)
        value = (node.text or "").strip()
        return value or None

    def ident(self, el: ET.Element | None, path: str | None = None) -> m.Identifier | None:
        node = el if path is None else self.find(el, path)
        value = self.text(node)
        if value is None:
            return None
        scheme = (node.get("schemeID") or "").strip() or None
        return m.Identifier(value=value, scheme_id=scheme)

    def decimal(self, el: ET.Element | None, path: str | None, bt: str) -> Decimal | None:
        node = el if path is None else self.find(el, path)
        value = self.text(node)
        if value is None:
            return None
        if not _DECIMAL.match(value):
            self.finding(
                "error",
                "DEC-NUMBER",
                f"Kein gültiger Zahlenwert in {self.path_of(node)}: '{value}'.",
                bt,
            )
            return None
        try:
            return Decimal(value)
        except InvalidOperation:
            return None

    def amount(
        self, el: ET.Element | None, path: str | None, bt: str, currency: str | None = "doc"
    ) -> Decimal | None:
        node = el if path is None else self.find(el, path)
        value = self.decimal(node, None, bt)
        if value is not None:
            expected = self.currency if currency == "doc" else currency
            given = (node.get("currencyID") or "").strip()
            if expected and given and given != expected:
                self.finding(
                    "error",
                    "DEC-CURRENCY",
                    f"Währung {given} in {self.path_of(node)} weicht von der erwarteten Währung {expected} ab.",
                    bt,
                )
        return value

    def date(self, el: ET.Element | None, path: str, bt: str) -> date | None:
        node = self.find(el, path)
        value = self.text(node)
        if value is None:
            return None
        match = _DATE.match(value)
        if match:
            if match.group(2):
                self.finding(
                    "warning",
                    "BR-TMP-6",
                    f"Datum mit Zeitzone in {self.path_of(node)}: '{value}'; übernommen wurde {match.group(1)}.",
                    bt,
                )
            try:
                return date.fromisoformat(match.group(1))
            except ValueError:
                pass
        self.finding(
            "error",
            "BR-TMP-6",
            f"Kein gültiges Datum (JJJJ-MM-TT) in {self.path_of(node)}: '{value}'.",
            bt,
        )
        return None

    def boolean(self, el: ET.Element, path: str) -> bool | None:
        node = self.find(el, path)
        value = self.text(node)
        if value in ("true", "1"):
            return True
        if value in ("false", "0"):
            return False
        where = self.path_of(node) if node is not None else self.path_of(el) + "/" + path
        self.finding(
            "error",
            "PEPPOL-EN16931-R043",
            f"ChargeIndicator muss 'true' oder 'false' sein ({where}: '{value}').",
        )
        return None

    def postal_address(self, el: ET.Element | None) -> m.PostalAddress | None:
        if el is None:
            return None
        lines = [self.text(line, "cbc:Line") for line in self.findall(el, "cac:AddressLine")]
        lines = [line for line in lines if line]
        address = m.PostalAddress(
            address_line_1=self.text(el, "cbc:StreetName"),
            address_line_2=self.text(el, "cbc:AdditionalStreetName"),
            address_line_3=lines[0] if lines else None,
            city=self.text(el, "cbc:CityName"),
            post_code=self.text(el, "cbc:PostalZone"),
            country_subdivision=self.text(el, "cbc:CountrySubentity"),
            country_code=self.text(el, "cac:Country/cbc:IdentificationCode"),
        )
        if len(lines) > 1:
            self.finding(
                "warning",
                "DEC-ADDRESS-LINE",
                f"Mehrere Anschriftszeilen 3 in {self.path_of(el)}; übernommen wurde die erste, weitere: "
                + "; ".join(lines[1:])
                + ".",
                "BT-162",
            )
        return address

    def contact(self, el: ET.Element | None) -> m.Contact | None:
        if el is None:
            return None
        return m.Contact(
            contact_point=self.text(el, "cbc:Name"),
            telephone=self.text(el, "cbc:Telephone"),
            email=self.text(el, "cbc:ElectronicMail"),
        )

    def party_tax_schemes(self, party: ET.Element) -> tuple[str | None, str | None]:
        """(VAT identifier, other tax registration identifier)."""
        vat = other = None
        for pts in self.findall(party, "cac:PartyTaxScheme"):
            scheme = (self.text(pts, "cac:TaxScheme/cbc:ID") or "").upper()
            value = self.text(pts, "cbc:CompanyID")
            if scheme == "VAT":
                vat = vat or value
            else:
                other = other or value
        return vat, other

    def seller(self, party: ET.Element | None) -> tuple[m.Seller | None, str | None]:
        """Seller and the SEPA creditor identifier (BT-90) if it is given at the seller."""
        if party is None:
            return None, None
        identifiers, sepa = [], None
        for pid in self.findall(party, "cac:PartyIdentification/cbc:ID"):
            ident = self.ident(pid)
            if ident is None:
                continue
            if (ident.scheme_id or "").upper() == "SEPA":
                sepa = sepa or ident.value
            else:
                identifiers.append(ident)
        legal = self.find(party, "cac:PartyLegalEntity")
        vat, tax_no = self.party_tax_schemes(party)
        return m.Seller(
            name=self.text(legal, "cbc:RegistrationName"),
            trading_name=self.text(party, "cac:PartyName/cbc:Name"),
            identifiers=identifiers,
            legal_registration_identifier=self.ident(legal, "cbc:CompanyID"),
            vat_identifier=vat,
            tax_registration_identifier=tax_no,
            additional_legal_information=self.text(legal, "cbc:CompanyLegalForm"),
            electronic_address=self.ident(party, "cbc:EndpointID"),
            postal_address=self.postal_address(self.find(party, "cac:PostalAddress")),
            contact=self.contact(self.find(party, "cac:Contact")),
        ), sepa

    def buyer(self, party: ET.Element | None) -> m.Buyer | None:
        if party is None:
            return None
        legal = self.find(party, "cac:PartyLegalEntity")
        vat, other = self.party_tax_schemes(party)
        if other:
            self.finding(
                "warning",
                "DEC-BUYER-TAX",
                f"Steuernummer beim Käufer ist im EN-16931-Modell nicht vorgesehen: '{other}'.",
                "BG-7",
            )
        return m.Buyer(
            name=self.text(legal, "cbc:RegistrationName"),
            trading_name=self.text(party, "cac:PartyName/cbc:Name"),
            identifier=self.ident(party, "cac:PartyIdentification/cbc:ID"),
            legal_registration_identifier=self.ident(legal, "cbc:CompanyID"),
            vat_identifier=vat,
            electronic_address=self.ident(party, "cbc:EndpointID"),
            postal_address=self.postal_address(self.find(party, "cac:PostalAddress")),
            contact=self.contact(self.find(party, "cac:Contact")),
        )

    def payee(self, party: ET.Element | None) -> tuple[m.Payee | None, str | None]:
        if party is None:
            return None, None
        identifier, sepa = None, None
        for pid in self.findall(party, "cac:PartyIdentification/cbc:ID"):
            ident = self.ident(pid)
            if ident is None:
                continue
            if (ident.scheme_id or "").upper() == "SEPA":
                sepa = sepa or ident.value
            else:
                identifier = identifier or ident
        return m.Payee(
            name=self.text(party, "cac:PartyName/cbc:Name"),
            identifier=identifier,
            legal_registration_identifier=self.ident(party, "cac:PartyLegalEntity/cbc:CompanyID"),
        ), sepa

    def tax_representative(self, party: ET.Element | None) -> m.SellerTaxRepresentative | None:
        if party is None:
            return None
        vat, _ = self.party_tax_schemes(party)
        return m.SellerTaxRepresentative(
            name=self.text(party, "cac:PartyName/cbc:Name"),
            vat_identifier=vat,
            postal_address=self.postal_address(self.find(party, "cac:PostalAddress")),
        )

    def period(self, el: ET.Element | None, bt_start: str, bt_end: str) -> m.Period | None:
        if el is None:
            return None
        return m.Period(
            start_date=self.date(el, "cbc:StartDate", bt_start),
            end_date=self.date(el, "cbc:EndDate", bt_end),
        )

    def payment_instructions(
        self, seller_sepa: str | None, payee_sepa: str | None
    ) -> m.PaymentInstructions | None:
        means = self.findall(self.root, "cac:PaymentMeans")
        creditor = payee_sepa or seller_sepa
        if not means and not creditor:
            return None
        first = means[0] if means else None
        code_el = self.find(first, "cbc:PaymentMeansCode")
        transfers: list[m.CreditTransfer] = []
        card = direct_debit = None
        variants = []
        for pm in means:
            code_node = self.find(pm, "cbc:PaymentMeansCode")
            variants.append(
                (
                    self.text(code_node),
                    (code_node.get("name") or "").strip() if code_node is not None else "",
                    self.text(pm, "cbc:PaymentID"),
                )
            )
            for acc in self.findall(pm, "cac:PayeeFinancialAccount"):
                transfers.append(
                    m.CreditTransfer(
                        account_identifier=self.text(acc, "cbc:ID"),
                        account_name=self.text(acc, "cbc:Name"),
                        service_provider_identifier=self.text(
                            acc, "cac:FinancialInstitutionBranch/cbc:ID"
                        ),
                    )
                )
            card_el = self.find(pm, "cac:CardAccount")
            if card_el is not None:
                self.text(card_el, "cbc:NetworkID")
                this_card = m.PaymentCard(
                    primary_account_number=self.text(card_el, "cbc:PrimaryAccountNumberID"),
                    holder_name=self.text(card_el, "cbc:HolderName"),
                )
                if card is None:
                    card = this_card
                else:
                    self.finding(
                        "warning",
                        "DEC-PAYMENT-MEANS",
                        "Mehrere Zahlungskarten angegeben; übernommen wurde die erste.",
                        "BG-18",
                    )
            mandate = self.find(pm, "cac:PaymentMandate")
            if mandate is not None:
                this_dd = m.DirectDebit(
                    mandate_reference=self.text(mandate, "cbc:ID"),
                    debited_account_identifier=self.text(
                        mandate, "cac:PayerFinancialAccount/cbc:ID"
                    ),
                )
                if direct_debit is None:
                    direct_debit = this_dd
                else:
                    self.finding(
                        "warning",
                        "DEC-PAYMENT-MEANS",
                        "Mehrere Lastschriftmandate angegeben; übernommen wurde das erste.",
                        "BG-19",
                    )
        if variants:
            code0, text0, ref0 = variants[0]
            conflicts = [
                (c, t, ref)
                for c, t, ref in variants[1:]
                if (c and c != code0) or (t and t != text0) or (ref and ref != ref0)
            ]
            if conflicts:
                others = "; ".join(
                    f"Code {c or '–'}, Text '{t}', Verwendungszweck '{ref or ''}'"
                    for c, t, ref in dict.fromkeys(conflicts)
                )
                self.finding(
                    "warning",
                    "DEC-PAYMENT-MEANS",
                    "Mehrere Zahlungsanweisungen mit abweichender Zahlungsart, abweichendem Text oder Verwendungszweck; "
                    f"übernommen wurde die erste (Code {code0 or '–'}), abweichend: {others}.",
                    "BG-16",
                )
        if creditor:
            direct_debit = direct_debit or m.DirectDebit()
            direct_debit.creditor_identifier = creditor
        return m.PaymentInstructions(
            payment_means_type_code=self.text(code_el),
            payment_means_text=((code_el.get("name") or "").strip() or None)
            if code_el is not None
            else None,
            remittance_information=self.text(first, "cbc:PaymentID"),
            credit_transfers=transfers,
            payment_card=card,
            direct_debit=direct_debit,
        )

    def document_allowance_charge(
        self, el: ET.Element
    ) -> tuple[bool | None, m.DocumentAllowanceCharge]:
        indicator = self.boolean(el, "cbc:ChargeIndicator")
        allowance = indicator is False
        tax = self.find(el, "cac:TaxCategory")
        if tax is not None:
            self.text(tax, "cac:TaxScheme/cbc:ID")
        return indicator, m.DocumentAllowanceCharge(
            amount=self.amount(el, "cbc:Amount", "BT-92" if allowance else "BT-99"),
            base_amount=self.amount(el, "cbc:BaseAmount", "BT-93" if allowance else "BT-100"),
            percentage=self.decimal(
                el, "cbc:MultiplierFactorNumeric", "BT-94" if allowance else "BT-101"
            ),
            vat_category_code=self.text(tax, "cbc:ID"),
            vat_rate=self.decimal(tax, "cbc:Percent", "BT-96" if allowance else "BT-103"),
            reason=self.text(el, "cbc:AllowanceChargeReason"),
            reason_code=self.text(el, "cbc:AllowanceChargeReasonCode"),
        )

    def line_allowance_charge(self, el: ET.Element) -> tuple[bool | None, m.LineAllowanceCharge]:
        indicator = self.boolean(el, "cbc:ChargeIndicator")
        allowance = indicator is False
        return indicator, m.LineAllowanceCharge(
            amount=self.amount(el, "cbc:Amount", "BT-136" if allowance else "BT-141"),
            base_amount=self.amount(el, "cbc:BaseAmount", "BT-137" if allowance else "BT-142"),
            percentage=self.decimal(
                el, "cbc:MultiplierFactorNumeric", "BT-138" if allowance else "BT-143"
            ),
            reason=self.text(el, "cbc:AllowanceChargeReason"),
            reason_code=self.text(el, "cbc:AllowanceChargeReasonCode"),
        )

    def supporting_document(self, el: ET.Element) -> m.SupportingDocument:
        attachment = self.find(el, "cac:Attachment")
        binary = self.find(attachment, "cbc:EmbeddedDocumentBinaryObject")
        attached = None
        if binary is not None:
            self.use(binary)
            content = re.sub(r"\s+", "", binary.text or "")
            size = None
            try:
                size = len(base64.b64decode(content, validate=True))
            except binascii.Error, ValueError:
                self.finding(
                    "error",
                    "DEC-ATTACHMENT",
                    f"Anhang in {self.path_of(binary)} ist kein gültiges Base64.",
                    "BT-125",
                )
            attached = m.AttachedDocument(
                mime_code=(binary.get("mimeCode") or "").strip() or None,
                filename=(binary.get("filename") or "").strip() or None,
                size_bytes=size,
                content_base64=content,
            )
        return m.SupportingDocument(
            reference=self.text(el, "cbc:ID"),
            description=self.text(el, "cbc:DocumentDescription"),
            external_location=self.text(attachment, "cac:ExternalReference/cbc:URI"),
            attached_document=attached,
        )

    def line(self, el: ET.Element, depth: int = 0) -> m.InvoiceLine:
        allowances, charges = [], []
        for ac in self.findall(el, "cac:AllowanceCharge"):
            indicator, value = self.line_allowance_charge(ac)
            if indicator is True:
                charges.append(value)
            elif indicator is False:
                allowances.append(value)

        object_identifier = None
        for ref in self.findall(el, "cac:DocumentReference"):
            type_code = self.text(ref, "cbc:DocumentTypeCode")
            if type_code == _DOCTYPE_OBJECT and object_identifier is None:
                object_identifier = self.ident(ref, "cbc:ID")
            else:
                self.used.discard(self.find(ref, "cbc:DocumentTypeCode"))

        quantity_el = self.find(el, self.quantity_tag)
        price = self.find(el, "cac:Price")
        price_details = None
        if price is not None:
            base_qty_el = self.find(price, "cbc:BaseQuantity")
            price_ac = self.findall(price, "cac:AllowanceCharge")
            discount = gross = None
            if price_ac:
                first = price_ac[0]
                indicator = self.boolean(first, "cbc:ChargeIndicator")
                if indicator is True:
                    self.finding(
                        "error",
                        "PEPPOL-EN16931-R044",
                        f"Zuschlag auf Preisebene ist nicht erlaubt ({self.path_of(first)}).",
                        "BT-147",
                    )
                discount = self.amount(first, "cbc:Amount", "BT-147")
                gross = self.amount(first, "cbc:BaseAmount", "BT-148")
                if len(price_ac) > 1:
                    self.finding(
                        "warning",
                        "DEC-PRICE",
                        f"Mehrere Preisabschläge in {self.path_of(price)}; übernommen wurde der erste.",
                        "BT-147",
                    )
            price_details = m.PriceDetails(
                item_net_price=self.amount(price, "cbc:PriceAmount", "BT-146"),
                item_price_discount=discount,
                item_gross_price=gross,
                item_price_base_quantity=self.decimal(base_qty_el, None, "BT-149"),
                item_price_base_quantity_unit_code=(
                    (base_qty_el.get("unitCode") or "").strip() or None
                )
                if base_qty_el is not None
                else None,
            )

        item_el = self.find(el, "cac:Item")
        item = vat = None
        if item_el is not None:
            tax_categories = self.findall(item_el, "cac:ClassifiedTaxCategory")
            if tax_categories:
                tax = tax_categories[0]
                self.text(tax, "cac:TaxScheme/cbc:ID")
                vat = m.LineVat(
                    category_code=self.text(tax, "cbc:ID"),
                    rate=self.decimal(tax, "cbc:Percent", "BT-152"),
                )
                if len(tax_categories) > 1:
                    self.finding(
                        "error",
                        "DEC-LINE-VAT",
                        f"Mehrere Umsatzsteuerkategorien in {self.path_of(item_el)}; übernommen wurde die erste.",
                        "BG-30",
                    )
            classifications = []
            for code in self.findall(
                item_el, "cac:CommodityClassification/cbc:ItemClassificationCode"
            ):
                value = self.text(code)
                if value:
                    classifications.append(
                        m.ClassificationIdentifier(
                            value=value,
                            scheme_id=(code.get("listID") or "").strip() or None,
                            scheme_version_id=(code.get("listVersionID") or "").strip() or None,
                        )
                    )
            attributes = [
                m.ItemAttribute(name=self.text(p, "cbc:Name"), value=self.text(p, "cbc:Value"))
                for p in self.findall(item_el, "cac:AdditionalItemProperty")
            ]
            item = m.Item(
                name=self.text(item_el, "cbc:Name"),
                description=self.text(item_el, "cbc:Description"),
                sellers_identifier=self.text(item_el, "cac:SellersItemIdentification/cbc:ID"),
                buyers_identifier=self.text(item_el, "cac:BuyersItemIdentification/cbc:ID"),
                standard_identifier=self.ident(item_el, "cac:StandardItemIdentification/cbc:ID"),
                classification_identifiers=classifications,
                country_of_origin=self.text(item_el, "cac:OriginCountry/cbc:IdentificationCode"),
                attributes=attributes,
            )

        return m.InvoiceLine(
            identifier=self.text(el, "cbc:ID"),
            note=self.text(el, "cbc:Note"),
            object_identifier=object_identifier,
            invoiced_quantity=self.decimal(quantity_el, None, "BT-129"),
            invoiced_quantity_unit_code=((quantity_el.get("unitCode") or "").strip() or None)
            if quantity_el is not None
            else None,
            net_amount=self.amount(el, "cbc:LineExtensionAmount", "BT-131"),
            purchase_order_line_reference=self.text(el, "cac:OrderLineReference/cbc:LineID"),
            buyer_accounting_reference=self.text(el, "cbc:AccountingCost"),
            period=self.period(self.find(el, "cac:InvoicePeriod"), "BT-134", "BT-135"),
            allowances=allowances,
            charges=charges,
            price_details=price_details,
            vat=vat,
            item=item,
            sub_lines=[self.line(sub, depth + 1) for sub in self.findall(el, self.sub_line_tag)],
        )

    def read(self) -> m.Invoice:
        r = self.root
        self.currency = self.text(r, "cbc:DocumentCurrencyCode")
        self.tax_currency = self.text(r, "cbc:TaxCurrencyCode")
        is_credit_note = self.kind == "CreditNote"

        notes = []
        for note_el in self.findall(r, "cbc:Note"):
            value = self.text(note_el)
            if value is None:
                continue
            match = _NOTE_CODE.match(value)
            notes.append(
                m.Note(subject_code=match.group(1), text=match.group(2).strip() or None)
                if match
                else m.Note(text=value)
            )

        project = self.text(r, "cac:ProjectReference/cbc:ID")
        invoiced_object = None
        supporting = []
        for ref in self.findall(r, "cac:AdditionalDocumentReference"):
            type_code = self.text(ref, "cbc:DocumentTypeCode")
            if type_code == _DOCTYPE_OBJECT and invoiced_object is None:
                invoiced_object = self.ident(ref, "cbc:ID")
            elif type_code == _DOCTYPE_PROJECT and is_credit_note and project is None:
                project = self.text(ref, "cbc:ID")
            else:
                if type_code:
                    self.used.discard(self.find(ref, "cbc:DocumentTypeCode"))
                supporting.append(self.supporting_document(ref))

        preceding = []
        for ref in self.findall(r, "cac:BillingReference/cac:InvoiceDocumentReference"):
            preceding.append(
                m.PrecedingInvoiceReference(
                    reference=self.text(ref, "cbc:ID"),
                    issue_date=self.date(ref, "cbc:IssueDate", "BT-26"),
                )
            )

        seller, seller_sepa = self.seller(self.find(r, "cac:AccountingSupplierParty/cac:Party"))
        buyer = self.buyer(self.find(r, "cac:AccountingCustomerParty/cac:Party"))
        payee, payee_sepa = self.payee(self.find(r, "cac:PayeeParty"))
        tax_rep = self.tax_representative(self.find(r, "cac:TaxRepresentativeParty"))

        delivery_el = self.find(r, "cac:Delivery")
        header_period = self.find(r, "cac:InvoicePeriod")
        period = self.period(header_period, "BT-73", "BT-74")
        vat_point_date_code = self.text(header_period, "cbc:DescriptionCode")
        delivery = None
        if delivery_el is not None or (period and (period.start_date or period.end_date)):
            location = self.find(delivery_el, "cac:DeliveryLocation")
            delivery = m.Delivery(
                deliver_to_party_name=self.text(
                    delivery_el, "cac:DeliveryParty/cac:PartyName/cbc:Name"
                ),
                deliver_to_location_identifier=self.ident(location, "cbc:ID"),
                actual_delivery_date=self.date(delivery_el, "cbc:ActualDeliveryDate", "BT-72"),
                invoicing_period=period
                if period and (period.start_date or period.end_date)
                else None,
                deliver_to_address=self.postal_address(self.find(location, "cac:Address")),
            )
        if len(self.findall(r, "cac:Delivery")) > 1:
            self.finding(
                "warning",
                "DEC-DELIVERY",
                "Mehrere Lieferinformationen (cac:Delivery); übernommen wurde die erste.",
                "BG-13",
            )

        instructions = self.payment_instructions(seller_sepa, payee_sepa)
        payment_terms = None
        terms = self.findall(r, "cac:PaymentTerms/cbc:Note")
        if terms:
            note_texts = [t for t in (self.text(n) for n in terms) if t]
            raw_first = terms[0].text or ""
            if note_texts:
                payment_terms, term_findings = parse_payment_terms(
                    raw_first, extra_notes=note_texts[1:]
                )
                self.findings.extend(term_findings)
        if is_credit_note:
            due_date = None
            for pm in self.findall(r, "cac:PaymentMeans"):
                value = self.date(pm, "cbc:PaymentDueDate", "BT-9")
                due_date = due_date or value
        else:
            due_date = self.date(r, "cbc:DueDate", "BT-9")

        allowances, charges = [], []
        for ac in self.findall(r, "cac:AllowanceCharge"):
            indicator, value = self.document_allowance_charge(ac)
            if indicator is True:
                charges.append(value)
            elif indicator is False:
                allowances.append(value)

        total_vat = total_vat_accounting = None
        breakdown = []
        for tax_total in self.findall(r, "cac:TaxTotal"):
            amount_el = self.find(tax_total, "cbc:TaxAmount")
            cur = (amount_el.get("currencyID") or "").strip() if amount_el is not None else ""
            if (
                self.tax_currency
                and cur == self.tax_currency
                and self.tax_currency != self.currency
            ):
                total_vat_accounting = self.amount(
                    amount_el, None, "BT-111", currency=self.tax_currency
                )
            else:
                value = self.amount(amount_el, None, "BT-110")
                if total_vat is not None and value is not None:
                    self.finding(
                        "error",
                        "PEPPOL-EN16931-R053",
                        "Mehr als ein Gesamtbetrag der Umsatzsteuer in Rechnungswährung (cac:TaxTotal).",
                        "BT-110",
                    )
                total_vat = value if total_vat is None else total_vat
            for sub in self.findall(tax_total, "cac:TaxSubtotal"):
                category = self.find(sub, "cac:TaxCategory")
                self.text(category, "cac:TaxScheme/cbc:ID")
                breakdown.append(
                    m.VatBreakdown(
                        taxable_amount=self.amount(sub, "cbc:TaxableAmount", "BT-116"),
                        tax_amount=self.amount(sub, "cbc:TaxAmount", "BT-117"),
                        category_code=self.text(category, "cbc:ID"),
                        rate=self.decimal(category, "cbc:Percent", "BT-119"),
                        exemption_reason_text=self.text(category, "cbc:TaxExemptionReason"),
                        exemption_reason_code=self.text(category, "cbc:TaxExemptionReasonCode"),
                    )
                )
        lmt = self.find(r, "cac:LegalMonetaryTotal")
        totals = None
        if lmt is not None or total_vat is not None:
            totals = m.Totals(
                sum_of_invoice_line_net_amount=self.amount(
                    lmt, "cbc:LineExtensionAmount", "BT-106"
                ),
                sum_of_allowances_on_document_level=self.amount(
                    lmt, "cbc:AllowanceTotalAmount", "BT-107"
                ),
                sum_of_charges_on_document_level=self.amount(
                    lmt, "cbc:ChargeTotalAmount", "BT-108"
                ),
                invoice_total_amount_without_vat=self.amount(
                    lmt, "cbc:TaxExclusiveAmount", "BT-109"
                ),
                invoice_total_vat_amount=total_vat,
                invoice_total_vat_amount_in_accounting_currency=total_vat_accounting,
                invoice_total_amount_with_vat=self.amount(lmt, "cbc:TaxInclusiveAmount", "BT-112"),
                paid_amount=self.amount(lmt, "cbc:PrepaidAmount", "BT-113"),
                rounding_amount=self.amount(lmt, "cbc:PayableRoundingAmount", "BT-114"),
                amount_due_for_payment=self.amount(lmt, "cbc:PayableAmount", "BT-115"),
            )

        third_party = [
            m.ThirdPartyPayment(
                type=self.text(p, "cbc:ID"),
                amount=self.amount(p, "cbc:PaidAmount", "BT-DEX-002"),
                description=self.text(p, "cbc:InstructionID"),
            )
            for p in self.findall(r, "cac:PrepaidPayment")
        ]

        type_code = self.text(
            r, "cbc:CreditNoteTypeCode" if is_credit_note else "cbc:InvoiceTypeCode"
        )
        invoice = m.Invoice(
            invoice_number=self.text(r, "cbc:ID"),
            issue_date=self.date(r, "cbc:IssueDate", "BT-2"),
            type_code=type_code,
            currency_code=self.currency,
            vat_accounting_currency_code=self.tax_currency,
            vat_point_date=self.date(r, "cbc:TaxPointDate", "BT-7"),
            vat_point_date_code=vat_point_date_code,
            payment_due_date=due_date,
            buyer_reference=self.text(r, "cbc:BuyerReference"),
            project_reference=project,
            contract_reference=self.text(r, "cac:ContractDocumentReference/cbc:ID"),
            purchase_order_reference=self.text(r, "cac:OrderReference/cbc:ID"),
            sales_order_reference=self.text(r, "cac:OrderReference/cbc:SalesOrderID"),
            receiving_advice_reference=self.text(r, "cac:ReceiptDocumentReference/cbc:ID"),
            despatch_advice_reference=self.text(r, "cac:DespatchDocumentReference/cbc:ID"),
            tender_or_lot_reference=self.text(r, "cac:OriginatorDocumentReference/cbc:ID"),
            invoiced_object_identifier=invoiced_object,
            buyer_accounting_reference=self.text(r, "cbc:AccountingCost"),
            payment_terms=payment_terms,
            notes=notes,
            process_control=m.ProcessControl(
                business_process_type=self.text(r, "cbc:ProfileID"),
                specification_identifier=self.text(r, "cbc:CustomizationID"),
            ),
            preceding_invoice_references=preceding,
            seller=seller,
            buyer=buyer,
            payee=payee,
            seller_tax_representative=tax_rep,
            delivery=delivery,
            payment_instructions=instructions,
            document_level_allowances=allowances,
            document_level_charges=charges,
            totals=totals,
            vat_breakdown=breakdown,
            supporting_documents=supporting,
            third_party_payments=third_party,
            lines=[self.line(el) for el in self.findall(r, self.line_tag)],
        )
        self.report_unmapped()
        return invoice

    def report_unmapped(self) -> None:
        has_used: dict[ET.Element, bool] = {}

        def mark(el: ET.Element) -> bool:
            result = el in self.used
            for child in el:
                result = mark(child) or result
            has_used[el] = result
            return result

        mark(self.root)
        counts: dict[str, int] = {}

        def walk(el: ET.Element) -> None:
            for child in el:
                if not has_used[child]:
                    path = self.path_of(child)
                    counts[path] = counts.get(path, 0) + 1
                else:
                    walk(child)

        walk(self.root)
        for path, count in counts.items():
            times = f" ({count}×)" if count > 1 else ""
            self.finding(
                "info",
                "DEC-UNMAPPED",
                f"Element {path}{times} gehört nicht zum EN-16931-Modell der XRechnung und wurde nicht übernommen.",
            )


def read_ubl(root: ET.Element) -> tuple[m.Invoice, str, list[m.Finding]]:
    reader = UblReader(root)
    invoice = reader.read()
    return invoice, reader.kind, reader.findings


def iter_lines(lines: Iterable[m.InvoiceLine]) -> Iterable[m.InvoiceLine]:
    for line in lines:
        yield line
        yield from iter_lines(line.sub_lines)
