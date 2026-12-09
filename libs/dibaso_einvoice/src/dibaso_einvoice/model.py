"""Pydantic model of an XRechnung invoice (EN 16931 semantic model + XRechnung 3.0 extension).

The model is syntax-neutral: every reader (UBL today, CII / ZUGFeRD later) fills the same
classes. Keys are the EN 16931 business terms in snake_case; every field carries in its JSON
Schema the BT / BG number ("x-bt"), the German XRechnung term ("x-term-de") and the XRechnung
cardinality ("x-cardinality").

Decoding is tolerant: nothing is required in the model, so an incomplete invoice still
decodes. Missing mandatory terms are reported as findings (see checks.py); the KoSIT
validator remains the authority on validity.

Amounts, quantities, prices and rates are Decimal and appear in JSON as strings, exactly as
written in the invoice (no float rounding). Dates are ISO 8601 (YYYY-MM-DD).

Decimals serialize as fixed-point strings exactly as in the invoice, never in exponent notation.
"""

from datetime import date
from decimal import Decimal
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, PlainSerializer, WithJsonSchema

Dec = Annotated[
    Decimal,
    PlainSerializer(lambda value: format(value, "f"), return_type=str, when_used="json"),
    WithJsonSchema({"type": "string", "pattern": r"^-?[0-9]+(\.[0-9]+)?$"}, mode="serialization"),
]


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


def term(
    code: str, de: str, en: str, card: str = "0..1", note: str = "", *, is_list: bool = False
) -> Any:
    """Field with the EN 16931 / XRechnung metadata in the JSON Schema."""
    description = f"{code} {en} ({de}), Kardinalität XRechnung {card}."
    if note:
        description += " " + note
    extra = {"x-bt": code, "x-term-de": de, "x-cardinality": card}
    if is_list:
        return Field(
            default_factory=list,
            title=f"{code} {de}",
            description=description,
            json_schema_extra=extra,
        )
    return Field(
        default=None, title=f"{code} {de}", description=description, json_schema_extra=extra
    )


class Identifier(_Model):
    """An identifier with an optional identification scheme (schemeID, e.g. 0088 = GLN, 0204 = Leitweg-ID)."""

    value: str = Field(title="Kennung", description="The identifier as written in the invoice.")
    scheme_id: str | None = Field(
        default=None,
        title="Kennung des Schemas",
        description="Identification scheme (ISO 6523 ICD / EAS code list), if given.",
    )


class ClassificationIdentifier(_Model):
    value: str = Field(title="Kennung der Artikelklassifizierung")
    scheme_id: str | None = Field(default=None, title="Kennung des Schemas (UNTDID 7143)")
    scheme_version_id: str | None = Field(default=None, title="Version des Schemas")


class PostalAddress(_Model):
    """BG-5 (Verkäufer) / BG-8 (Käufer) / BG-12 (Steuervertreter) / BG-15 (Lieferanschrift)."""

    address_line_1: str | None = term("BT-35/50/64/75", "Anschriftszeile 1", "Address line 1")
    address_line_2: str | None = term("BT-36/51/65/76", "Anschriftszeile 2", "Address line 2")
    address_line_3: str | None = term("BT-162/163/164/165", "Anschriftszeile 3", "Address line 3")
    city: str | None = term(
        "BT-37/52/66/77", "Stadt", "City", "1..1 (Verkäufer, Käufer, Lieferanschrift)"
    )
    post_code: str | None = term(
        "BT-38/53/67/78", "Postleitzahl", "Post code", "1..1 (Verkäufer, Käufer)"
    )
    country_subdivision: str | None = term("BT-39/54/68/79", "Region", "Country subdivision")
    country_code: str | None = term(
        "BT-40/55/69/80", "Ländercode", "Country code", "1..1", "ISO 3166-1 alpha-2."
    )


class Contact(_Model):
    """BG-6 (Kontaktinformationen des Verkäufers) / BG-9 (des Käufers)."""

    contact_point: str | None = term(
        "BT-41/56", "Kontaktstelle", "Contact point", "1..1 (Verkäufer, BR-DE-5)"
    )
    telephone: str | None = term(
        "BT-42/57", "Telefonnummer", "Telephone number", "1..1 (Verkäufer, BR-DE-6)"
    )
    email: str | None = term(
        "BT-43/58", "E-Mail-Adresse", "Email address", "1..1 (Verkäufer, BR-DE-7)"
    )


class Note(_Model):
    """BG-1 Rechnungsbemerkung."""

    subject_code: str | None = term(
        "BT-21",
        "Betreff der Rechnungsbemerkung",
        "Invoice note subject code",
        note="UNTDID 4451, in UBL als #CODE# vor dem Text.",
    )
    text: str | None = term("BT-22", "Rechnungsbemerkung", "Invoice note", "1..1")


class ProcessControl(_Model):
    """BG-2 Prozesssteuerung."""

    business_process_type: str | None = term(
        "BT-23", "Geschäftsprozesstyp", "Business process type"
    )
    specification_identifier: str | None = term(
        "BT-24",
        "Spezifikationskennung",
        "Specification identifier",
        "1..1",
        "Für XRechnung 3.0: urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0 (BR-DE-21).",
    )


class PrecedingInvoiceReference(_Model):
    """BG-3 Rechnungsreferenz auf vorausgegangene Rechnungen."""

    reference: str | None = term(
        "BT-25", "Referenz auf die vorausgegangene Rechnung", "Preceding Invoice reference", "1..1"
    )
    issue_date: date | None = term(
        "BT-26", "Rechnungsdatum der vorausgegangenen Rechnung", "Preceding Invoice issue date"
    )


class Seller(_Model):
    """BG-4 Verkäufer."""

    name: str | None = term("BT-27", "Name des Verkäufers", "Seller name", "1..1")
    trading_name: str | None = term("BT-28", "Handelsname des Verkäufers", "Seller trading name")
    identifiers: list[Identifier] = term(
        "BT-29", "Kennung des Verkäufers", "Seller identifier", "0..n", is_list=True
    )
    legal_registration_identifier: Identifier | None = term(
        "BT-30",
        "Kennung der rechtlichen Registrierung des Verkäufers",
        "Seller legal registration identifier",
    )
    vat_identifier: str | None = term(
        "BT-31",
        "Umsatzsteuer-Identifikationsnummer des Verkäufers",
        "Seller VAT identifier",
        note="BT-31 oder BT-32 ist Pflicht (BR-DE-16).",
    )
    tax_registration_identifier: str | None = term(
        "BT-32", "Steuernummer des Verkäufers", "Seller tax registration identifier"
    )
    additional_legal_information: str | None = term(
        "BT-33",
        "Weitere rechtliche Informationen zum Verkäufer",
        "Seller additional legal information",
    )
    electronic_address: Identifier | None = term(
        "BT-34",
        "Elektronische Adresse des Verkäufers",
        "Seller electronic address",
        "1..1",
        "scheme_id = EAS-Code (z. B. 9930 USt-IdNr. DE, 0088 GLN, EM E-Mail).",
    )
    postal_address: PostalAddress | None = term(
        "BG-5", "Postanschrift des Verkäufers", "Seller postal address", "1..1"
    )
    contact: Contact | None = term(
        "BG-6",
        "Kontaktinformationen des Verkäufers",
        "Seller contact",
        "1..1",
        "Pflicht nach BR-DE-2.",
    )


class Buyer(_Model):
    """BG-7 Käufer."""

    name: str | None = term("BT-44", "Name des Käufers", "Buyer name", "1..1")
    trading_name: str | None = term("BT-45", "Handelsname des Käufers", "Buyer trading name")
    identifier: Identifier | None = term("BT-46", "Kennung des Käufers", "Buyer identifier")
    legal_registration_identifier: Identifier | None = term(
        "BT-47",
        "Kennung der rechtlichen Registrierung des Käufers",
        "Buyer legal registration identifier",
    )
    vat_identifier: str | None = term(
        "BT-48", "Umsatzsteuer-Identifikationsnummer des Käufers", "Buyer VAT identifier"
    )
    electronic_address: Identifier | None = term(
        "BT-49",
        "Elektronische Adresse des Käufers",
        "Buyer electronic address",
        "1..1",
        "scheme_id = EAS-Code (z. B. 0204 Leitweg-ID, 9930 USt-IdNr. DE).",
    )
    postal_address: PostalAddress | None = term(
        "BG-8", "Postanschrift des Käufers", "Buyer postal address", "1..1"
    )
    contact: Contact | None = term("BG-9", "Kontaktinformationen des Käufers", "Buyer contact")


class Payee(_Model):
    """BG-10 Zahlungsempfänger (wenn abweichend vom Verkäufer)."""

    name: str | None = term("BT-59", "Name des Zahlungsempfängers", "Payee name", "1..1")
    identifier: Identifier | None = term(
        "BT-60", "Kennung des Zahlungsempfängers", "Payee identifier"
    )
    legal_registration_identifier: Identifier | None = term(
        "BT-61",
        "Kennung der rechtlichen Registrierung des Zahlungsempfängers",
        "Payee legal registration identifier",
    )


class SellerTaxRepresentative(_Model):
    """BG-11 Steuervertreter des Verkäufers."""

    name: str | None = term(
        "BT-62",
        "Name des Steuervertreters des Verkäufers",
        "Seller tax representative name",
        "1..1",
    )
    vat_identifier: str | None = term(
        "BT-63",
        "Umsatzsteuer-Identifikationsnummer des Steuervertreters",
        "Seller tax representative VAT identifier",
        "1..1",
    )
    postal_address: PostalAddress | None = term(
        "BG-12",
        "Postanschrift des Steuervertreters",
        "Seller tax representative postal address",
        "1..1",
    )


class Period(_Model):
    """BG-14 Rechnungszeitraum / BG-26 Rechnungszeitraum der Position."""

    start_date: date | None = term(
        "BT-73/134", "Anfangsdatum des Rechnungszeitraums", "Invoicing period start date"
    )
    end_date: date | None = term(
        "BT-74/135", "Enddatum des Rechnungszeitraums", "Invoicing period end date"
    )


class Delivery(_Model):
    """BG-13 Lieferinformationen (mit BG-14 Rechnungszeitraum und BG-15 Lieferanschrift)."""

    deliver_to_party_name: str | None = term(
        "BT-70", "Name des Waren- oder Dienstleistungsempfängers", "Deliver to party name"
    )
    deliver_to_location_identifier: Identifier | None = term(
        "BT-71", "Kennung des Lieferorts", "Deliver to location identifier"
    )
    actual_delivery_date: date | None = term(
        "BT-72", "Tatsächliches Lieferdatum", "Actual delivery date"
    )
    invoicing_period: Period | None = term("BG-14", "Rechnungszeitraum", "Invoicing period")
    deliver_to_address: PostalAddress | None = term(
        "BG-15", "Lieferanschrift", "Deliver to address"
    )


class CreditTransfer(_Model):
    """BG-17 Überweisung."""

    account_identifier: str | None = term(
        "BT-84",
        "Kennung des Zahlungskontos",
        "Payment account identifier",
        "1..1",
        "IBAN bei SEPA.",
    )
    account_name: str | None = term("BT-85", "Name des Zahlungskontos", "Payment account name")
    service_provider_identifier: str | None = term(
        "BT-86",
        "Kennung des Zahlungsdienstleisters",
        "Payment service provider identifier",
        note="BIC.",
    )


class PaymentCard(_Model):
    """BG-18 Informationen zur Zahlungskarte."""

    primary_account_number: str | None = term(
        "BT-87",
        "Kartennummer",
        "Payment card primary account number",
        "1..1",
        "Nur die letzten 4 bis 6 Stellen.",
    )
    holder_name: str | None = term("BT-88", "Name des Karteninhabers", "Payment card holder name")


class DirectDebit(_Model):
    """BG-19 Lastschrift."""

    mandate_reference: str | None = term(
        "BT-89", "Kennung der Mandatsreferenz", "Mandate reference identifier"
    )
    creditor_identifier: str | None = term(
        "BT-90",
        "Kennung des Gläubigers",
        "Bank assigned creditor identifier",
        note="SEPA-Gläubiger-ID (in UBL schemeID SEPA beim Verkäufer oder Zahlungsempfänger).",
    )
    debited_account_identifier: str | None = term(
        "BT-91", "Kennung des zu belastenden Kontos", "Debited account identifier"
    )


class PaymentInstructions(_Model):
    """BG-16 Zahlungsanweisungen."""

    payment_means_type_code: str | None = term(
        "BT-81",
        "Code für die Zahlungsart",
        "Payment means type code",
        "1..1",
        "UNTDID 4461, z. B. 58 SEPA-Überweisung, 59 SEPA-Lastschrift, 30 Überweisung.",
    )
    payment_means_text: str | None = term("BT-82", "Text zur Zahlungsart", "Payment means text")
    remittance_information: str | None = term("BT-83", "Verwendungszweck", "Remittance information")
    credit_transfers: list[CreditTransfer] = term(
        "BG-17", "Überweisung", "Credit transfer", "0..n", is_list=True
    )
    payment_card: PaymentCard | None = term(
        "BG-18", "Informationen zur Zahlungskarte", "Payment card information"
    )
    direct_debit: DirectDebit | None = term("BG-19", "Lastschrift", "Direct debit")


class CashDiscount(_Model):
    """One Skonto line of BT-20 in the XRechnung syntax (BR-DE-18):
    #SKONTO#TAGE=n#PROZENT=p.pp#[BASISBETRAG=b.bb#]"""

    days: int | None = Field(default=None, title="TAGE", description="Anzahl Tage (TAGE=).")
    percent: Dec | None = Field(
        default=None, title="PROZENT", description="Skonto-Prozentsatz (PROZENT=)."
    )
    base_amount: Dec | None = Field(
        default=None,
        title="BASISBETRAG",
        description="Basisbetrag (BASISBETRAG=), nur wenn in der Zeile angegeben.",
    )
    raw: str = Field(title="Originalzeile", description="The line exactly as written in BT-20.")


class PaymentTerms(_Model):
    """BT-20 Zahlungsbedingungen, decoded."""

    note: str | None = term(
        "BT-20",
        "Zahlungsbedingungen",
        "Payment terms",
        note="Unveränderter Text; Skonto-Zeilen zusätzlich strukturiert in 'cash_discounts'.",
    )
    cash_discounts: list[CashDiscount] = Field(
        default_factory=list,
        title="Skonto-Zeilen (#SKONTO#)",
        description="Lines of BT-20 in the XRechnung syntax "
        "#SKONTO#TAGE=n#PROZENT=p.pp#[BASISBETRAG=b.bb#].",
    )
    free_text: list[str] = Field(
        default_factory=list,
        title="Freitextzeilen",
        description="Non-empty lines of BT-20 that are not Skonto lines.",
    )


class DocumentAllowanceCharge(_Model):
    """BG-20 Abschläge auf Dokumentenebene / BG-21 Zuschläge auf Dokumentenebene."""

    amount: Dec | None = term("BT-92/99", "Betrag", "Amount", "1..1")
    base_amount: Dec | None = term("BT-93/100", "Grundbetrag", "Base amount")
    percentage: Dec | None = term("BT-94/101", "Prozentsatz", "Percentage")
    vat_category_code: str | None = term(
        "BT-95/102", "Code der Umsatzsteuerkategorie", "VAT category code", "1..1"
    )
    vat_rate: Dec | None = term("BT-96/103", "Umsatzsteuersatz", "VAT rate")
    reason: str | None = term("BT-97/104", "Grund", "Reason")
    reason_code: str | None = term(
        "BT-98/105", "Code für den Grund", "Reason code", note="UNTDID 5189 / 7161."
    )


class Totals(_Model):
    """BG-22 Gesamtbeträge der Rechnung."""

    sum_of_invoice_line_net_amount: Dec | None = term(
        "BT-106",
        "Summe der Nettobeträge aller Rechnungspositionen",
        "Sum of Invoice line net amount",
        "1..1",
    )
    sum_of_allowances_on_document_level: Dec | None = term(
        "BT-107", "Summe der Abschläge auf Dokumentenebene", "Sum of allowances on document level"
    )
    sum_of_charges_on_document_level: Dec | None = term(
        "BT-108", "Summe der Zuschläge auf Dokumentenebene", "Sum of charges on document level"
    )
    invoice_total_amount_without_vat: Dec | None = term(
        "BT-109",
        "Gesamtbetrag der Rechnung ohne Umsatzsteuer",
        "Invoice total amount without VAT",
        "1..1",
    )
    invoice_total_vat_amount: Dec | None = term(
        "BT-110", "Gesamtbetrag der Rechnungsumsatzsteuer", "Invoice total VAT amount"
    )
    invoice_total_vat_amount_in_accounting_currency: Dec | None = term(
        "BT-111",
        "Gesamtbetrag der Umsatzsteuer in Buchungswährung",
        "Invoice total VAT amount in accounting currency",
        note="In der Währung BT-6.",
    )
    invoice_total_amount_with_vat: Dec | None = term(
        "BT-112",
        "Gesamtbetrag der Rechnung einschließlich Umsatzsteuer",
        "Invoice total amount with VAT",
        "1..1",
    )
    paid_amount: Dec | None = term("BT-113", "Vorauszahlungsbetrag", "Paid amount")
    rounding_amount: Dec | None = term("BT-114", "Rundungsbetrag", "Rounding amount")
    amount_due_for_payment: Dec | None = term(
        "BT-115", "Fälliger Zahlungsbetrag", "Amount due for payment", "1..1"
    )


class VatBreakdown(_Model):
    """BG-23 Aufschlüsselung der Umsatzsteuer."""

    taxable_amount: Dec | None = term(
        "BT-116",
        "Steuerbasisbetrag der Umsatzsteuerkategorie",
        "VAT category taxable amount",
        "1..1",
    )
    tax_amount: Dec | None = term(
        "BT-117", "Steuerbetrag der Umsatzsteuerkategorie", "VAT category tax amount", "1..1"
    )
    category_code: str | None = term(
        "BT-118",
        "Code der Umsatzsteuerkategorie",
        "VAT category code",
        "1..1",
        "UNTDID 5305: S, Z, E, AE, K, G, O, L, M.",
    )
    rate: Dec | None = term("BT-119", "Umsatzsteuersatz der Kategorie", "VAT category rate", "1..1")
    exemption_reason_text: str | None = term(
        "BT-120", "Grund der Steuerbefreiung", "VAT exemption reason text"
    )
    exemption_reason_code: str | None = term(
        "BT-121",
        "Code für den Grund der Steuerbefreiung",
        "VAT exemption reason code",
        note="VATEX-Codeliste.",
    )


class AttachedDocument(_Model):
    """BT-125 Angehängtes Dokument."""

    mime_code: str | None = Field(
        default=None, title="MIME-Code", description="mimeCode, e.g. application/pdf."
    )
    filename: str | None = Field(default=None, title="Dateiname")
    size_bytes: int | None = Field(
        default=None, title="Größe in Bytes", description="Size after base64 decoding."
    )
    content_base64: str | None = Field(
        default=None,
        title="Inhalt (Base64)",
        description="Content as in the invoice (whitespace removed); omitted with --strip-attachments.",
    )


class SupportingDocument(_Model):
    """BG-24 Rechnungsbegründende Unterlagen."""

    reference: str | None = term(
        "BT-122",
        "Kennung der rechnungsbegründenden Unterlage",
        "Supporting document reference",
        "1..1",
    )
    description: str | None = term(
        "BT-123",
        "Beschreibung der rechnungsbegründenden Unterlage",
        "Supporting document description",
    )
    external_location: str | None = term(
        "BT-124", "Externer Speicherort", "External document location"
    )
    attached_document: AttachedDocument | None = term(
        "BT-125", "Angehängtes Dokument", "Attached document"
    )


class ThirdPartyPayment(_Model):
    """BG-DEX-09 Zahlung durch Dritte (XRechnung-Extension)."""

    type: str | None = term(
        "BT-DEX-001", "Art der Zahlung durch Dritte", "Third party payment type", "1..1"
    )
    amount: Dec | None = term(
        "BT-DEX-002", "Betrag der Zahlung durch Dritte", "Third party payment amount", "1..1"
    )
    description: str | None = term(
        "BT-DEX-003",
        "Beschreibung der Zahlung durch Dritte",
        "Third party payment description",
        "1..1",
    )


class LineAllowanceCharge(_Model):
    """BG-27 Abschläge / BG-28 Zuschläge auf Ebene der Rechnungsposition."""

    amount: Dec | None = term("BT-136/141", "Betrag", "Amount", "1..1")
    base_amount: Dec | None = term("BT-137/142", "Grundbetrag", "Base amount")
    percentage: Dec | None = term("BT-138/143", "Prozentsatz", "Percentage")
    reason: str | None = term("BT-139/144", "Grund", "Reason")
    reason_code: str | None = term("BT-140/145", "Code für den Grund", "Reason code")


class PriceDetails(_Model):
    """BG-29 Preiseinzelheiten."""

    item_net_price: Dec | None = term("BT-146", "Nettopreis des Artikels", "Item net price", "1..1")
    item_price_discount: Dec | None = term(
        "BT-147", "Rabatt auf den Artikelpreis", "Item price discount"
    )
    item_gross_price: Dec | None = term("BT-148", "Bruttopreis des Artikels", "Item gross price")
    item_price_base_quantity: Dec | None = term(
        "BT-149", "Basismenge zum Artikelpreis", "Item price base quantity"
    )
    item_price_base_quantity_unit_code: str | None = term(
        "BT-150",
        "Code der Maßeinheit der Basismenge",
        "Item price base quantity unit of measure code",
    )


class LineVat(_Model):
    """BG-30 Umsatzsteuerinformationen der Rechnungsposition."""

    category_code: str | None = term(
        "BT-151",
        "Code der Umsatzsteuerkategorie des Artikels",
        "Invoiced item VAT category code",
        "1..1",
    )
    rate: Dec | None = term("BT-152", "Umsatzsteuersatz des Artikels", "Invoiced item VAT rate")


class ItemAttribute(_Model):
    """BG-32 Artikelattribute."""

    name: str | None = term("BT-160", "Name des Artikelattributs", "Item attribute name", "1..1")
    value: str | None = term("BT-161", "Wert des Artikelattributs", "Item attribute value", "1..1")


class Item(_Model):
    """BG-31 Artikelinformationen."""

    name: str | None = term("BT-153", "Artikelname", "Item name", "1..1")
    description: str | None = term("BT-154", "Artikelbeschreibung", "Item description")
    sellers_identifier: str | None = term(
        "BT-155", "Artikelkennung des Verkäufers", "Item Seller's identifier"
    )
    buyers_identifier: str | None = term(
        "BT-156", "Artikelkennung des Käufers", "Item Buyer's identifier"
    )
    standard_identifier: Identifier | None = term(
        "BT-157", "Kennung eines Artikels nach registriertem Schema", "Item standard identifier"
    )
    classification_identifiers: list[ClassificationIdentifier] = term(
        "BT-158",
        "Kennung der Artikelklassifizierung",
        "Item classification identifier",
        "0..n",
        is_list=True,
    )
    country_of_origin: str | None = term(
        "BT-159", "Code des Herkunftslandes des Artikels", "Item country of origin"
    )
    attributes: list[ItemAttribute] = term(
        "BG-32", "Artikelattribute", "Item attributes", "0..n", is_list=True
    )


class InvoiceLine(_Model):
    """BG-25 Rechnungsposition (bei Gutschriften die Gutschriftposition)."""

    identifier: str | None = term(
        "BT-126", "Kennung der Rechnungsposition", "Invoice line identifier", "1..1"
    )
    note: str | None = term("BT-127", "Freitext zur Rechnungsposition", "Invoice line note")
    object_identifier: Identifier | None = term(
        "BT-128", "Objektkennung auf Ebene der Rechnungsposition", "Invoice line object identifier"
    )
    invoiced_quantity: Dec | None = term(
        "BT-129",
        "In Rechnung gestellte Menge",
        "Invoiced quantity",
        "1..1",
        "Bei Gutschriften die gutgeschriebene Menge.",
    )
    invoiced_quantity_unit_code: str | None = term(
        "BT-130",
        "Einheit der Menge",
        "Invoiced quantity unit of measure code",
        "1..1",
        "UN/ECE Rec. 20 / 21, z. B. H87 Stück, KGM Kilogramm.",
    )
    net_amount: Dec | None = term(
        "BT-131", "Nettobetrag der Rechnungsposition", "Invoice line net amount", "1..1"
    )
    purchase_order_line_reference: str | None = term(
        "BT-132", "Referenz der Bestellposition", "Referenced purchase order line reference"
    )
    buyer_accounting_reference: str | None = term(
        "BT-133",
        "Buchungsreferenz des Käufers der Rechnungsposition",
        "Invoice line Buyer accounting reference",
    )
    period: Period | None = term("BG-26", "Rechnungszeitraum der Position", "Invoice line period")
    allowances: list[LineAllowanceCharge] = term(
        "BG-27",
        "Abschläge auf Ebene der Rechnungsposition",
        "Invoice line allowances",
        "0..n",
        is_list=True,
    )
    charges: list[LineAllowanceCharge] = term(
        "BG-28",
        "Zuschläge auf Ebene der Rechnungsposition",
        "Invoice line charges",
        "0..n",
        is_list=True,
    )
    price_details: PriceDetails | None = term("BG-29", "Preiseinzelheiten", "Price details", "1..1")
    vat: LineVat | None = term(
        "BG-30", "Umsatzsteuerinformationen der Rechnungsposition", "Line VAT information", "1..1"
    )
    item: Item | None = term("BG-31", "Artikelinformationen", "Item information", "1..1")
    sub_lines: list[InvoiceLine] = term(
        "BG-DEX-01",
        "Unterposition",
        "Sub invoice line",
        "0..n",
        "XRechnung-Extension: Unterpositionen (rekursiv).",
        is_list=True,
    )


class Invoice(_Model):
    """EN 16931 invoice / credit note (XRechnung 3.0)."""

    invoice_number: str | None = term("BT-1", "Rechnungsnummer", "Invoice number", "1..1")
    issue_date: date | None = term("BT-2", "Rechnungsdatum", "Invoice issue date", "1..1")
    type_code: str | None = term(
        "BT-3",
        "Code für den Rechnungstyp",
        "Invoice type code",
        "1..1",
        "UNTDID 1001; XRechnung erlaubt 326, 380, 384, 389, 381, 875, 876, 877 (BR-DE-17).",
    )
    currency_code: str | None = term(
        "BT-5", "Code für die Rechnungswährung", "Invoice currency code", "1..1", "ISO 4217."
    )
    vat_accounting_currency_code: str | None = term(
        "BT-6", "Code für die Umsatzsteuer-Buchungswährung", "VAT accounting currency code"
    )
    vat_point_date: date | None = term(
        "BT-7", "Abrechnungsdatum der Umsatzsteuer", "Value added tax point date"
    )
    vat_point_date_code: str | None = term(
        "BT-8", "Code für das Abrechnungsdatum der Umsatzsteuer", "Value added tax point date code"
    )
    payment_due_date: date | None = term("BT-9", "Fälligkeitsdatum der Zahlung", "Payment due date")
    buyer_reference: str | None = term(
        "BT-10",
        "Käuferreferenz",
        "Buyer reference",
        "1..1",
        "In Deutschland: Leitweg-ID bei öffentlichen Auftraggebern (BR-DE-15).",
    )
    project_reference: str | None = term("BT-11", "Projektreferenz", "Project reference")
    contract_reference: str | None = term("BT-12", "Vertragsreferenz", "Contract reference")
    purchase_order_reference: str | None = term(
        "BT-13", "Bestellreferenz", "Purchase order reference"
    )
    sales_order_reference: str | None = term("BT-14", "Auftragsreferenz", "Sales order reference")
    receiving_advice_reference: str | None = term(
        "BT-15", "Referenz der Wareneingangsmeldung", "Receiving advice reference"
    )
    despatch_advice_reference: str | None = term(
        "BT-16", "Referenz der Versandanzeige", "Despatch advice reference"
    )
    tender_or_lot_reference: str | None = term(
        "BT-17", "Ausschreibungs- oder Losreferenz", "Tender or lot reference"
    )
    invoiced_object_identifier: Identifier | None = term(
        "BT-18", "Objektkennung", "Invoiced object identifier"
    )
    buyer_accounting_reference: str | None = term(
        "BT-19", "Buchungsreferenz des Käufers", "Buyer accounting reference"
    )
    payment_terms: PaymentTerms | None = term("BT-20", "Zahlungsbedingungen", "Payment terms")
    notes: list[Note] = term("BG-1", "Rechnungsbemerkung", "Invoice note", "0..n", is_list=True)
    process_control: ProcessControl | None = term(
        "BG-2", "Prozesssteuerung", "Process control", "1..1"
    )
    preceding_invoice_references: list[PrecedingInvoiceReference] = term(
        "BG-3",
        "Rechnungsreferenz auf vorausgegangene Rechnungen",
        "Preceding Invoice reference",
        "0..n",
        "Pflicht bei Rechnungstyp 384 (BR-DE-26).",
        is_list=True,
    )
    seller: Seller | None = term("BG-4", "Verkäufer", "Seller", "1..1")
    buyer: Buyer | None = term("BG-7", "Käufer", "Buyer", "1..1")
    payee: Payee | None = term("BG-10", "Zahlungsempfänger", "Payee")
    seller_tax_representative: SellerTaxRepresentative | None = term(
        "BG-11", "Steuervertreter des Verkäufers", "Seller tax representative party"
    )
    delivery: Delivery | None = term("BG-13", "Lieferinformationen", "Delivery information")
    payment_instructions: PaymentInstructions | None = term(
        "BG-16", "Zahlungsanweisungen", "Payment instructions", "1..1", "Pflicht nach BR-DE-1."
    )
    document_level_allowances: list[DocumentAllowanceCharge] = term(
        "BG-20", "Abschläge auf Dokumentenebene", "Document level allowances", "0..n", is_list=True
    )
    document_level_charges: list[DocumentAllowanceCharge] = term(
        "BG-21", "Zuschläge auf Dokumentenebene", "Document level charges", "0..n", is_list=True
    )
    totals: Totals | None = term("BG-22", "Gesamtbeträge der Rechnung", "Document totals", "1..1")
    vat_breakdown: list[VatBreakdown] = term(
        "BG-23", "Aufschlüsselung der Umsatzsteuer", "VAT breakdown", "1..n", is_list=True
    )
    supporting_documents: list[SupportingDocument] = term(
        "BG-24",
        "Rechnungsbegründende Unterlagen",
        "Additional supporting documents",
        "0..n",
        is_list=True,
    )
    third_party_payments: list[ThirdPartyPayment] = term(
        "BG-DEX-09",
        "Zahlung durch Dritte",
        "Third party payment",
        "0..n",
        "XRechnung-Extension.",
        is_list=True,
    )
    lines: list[InvoiceLine] = term(
        "BG-25", "Rechnungsposition", "Invoice line", "1..n", is_list=True
    )


class Finding(_Model):
    """A plausibility finding of the decoder (no replacement for the KoSIT validator)."""

    severity: Literal["error", "warning", "info"] = Field(
        title="Schwere",
        description="error = Pflichtangabe fehlt oder Summe stimmt nicht; warning = auffällig; info = Hinweis.",
    )
    rule: str = Field(
        title="Regel",
        description="Rule identifier, e.g. BR-CO-10, BR-DE-15, or DEC-* for decoder rules.",
    )
    bt: str | None = Field(default=None, title="BT / BG", description="Business term(s) concerned.")
    message: str = Field(title="Meldung", description="German message.")


class DecoderInfo(_Model):
    syntax: Literal["UBL"] = Field(
        title="Syntax", description="Syntax of the input (UBL; CII and ZUGFeRD are planned)."
    )
    document_kind: Literal["Invoice", "CreditNote"] = Field(title="Belegart (UBL-Wurzelelement)")
    specification: str | None = Field(
        default=None,
        title="Spezifikation",
        description="Derived from BT-24, e.g. 'XRechnung 3.0', 'XRechnung 3.0 Extension', 'XRechnung 3.0 CVD 0.9'.",
    )
    xrechnung_version: str | None = Field(
        default=None, title="XRechnung-Version", description="e.g. 3.0; empty if not XRechnung."
    )
    is_xrechnung_extension: bool = Field(
        default=False,
        title="XRechnung-Extension",
        description="BT-24 names the XRechnung extension (Unterpositionen, Zahlung durch Dritte).",
    )
    is_cvd: bool = Field(
        default=False,
        title="XRechnung CVD",
        description="BT-24 names the XRechnung CVD variant (Clean Vehicles Directive).",
    )


class DecodedInvoice(_Model):
    """Output of the decoder: the invoice data, information about the decoding and the findings."""

    decoder: DecoderInfo = Field(title="Decoder")
    invoice: Invoice = Field(title="Rechnung")
    findings: list[Finding] = Field(
        default_factory=list,
        title="Befunde",
        description="Plausibility findings; empty when nothing was noticed.",
    )


InvoiceLine.model_rebuild()
