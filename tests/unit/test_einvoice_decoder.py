"""dibaso_einvoice decoder: input safety, EN 16931 mapping, and the same verdict as the KoSIT validator on its test suite and on faulty variants."""

import json
from datetime import date
from decimal import Decimal as D
from pathlib import Path

import jsonschema
import pytest
from defusedxml.ElementTree import parse
from dibaso_common.errors import AppError
from dibaso_einvoice import decode, json_schema, to_dict
from dibaso_einvoice.model import PriceDetails

FIXTURES = Path(__file__).parents[1] / "fixtures" / "einvoice"
KOSIT = FIXTURES / "kosit"
NAV = FIXTURES / "handmade"
INVOICE = (NAV / "rechnung_380_skonto.xml").read_bytes()
LEVEL = {"error": "error", "warning": "warning", "information": "info"}
RESULTS = {
    folder: json.loads((folder / "validator_results.json").read_text()) for folder in (KOSIT, NAV)
}
SUITE = sorted(KOSIT.glob("*.xml")) + sorted(NAV.glob("*.xml"))
NOT_CHECKED = {"BR-CL-13", "UBL-CR-646", "UBL-CR-470", "BR-CO-16"}
LINE_TAGS = tuple(
    f"{{urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2}}{tag}"
    for tag in ("InvoiceLine", "CreditNoteLine")
)
VARIANTS = {
    "ohne_kaeuferreferenz": (
        "rechnung_380_skonto.xml",
        [("  <cbc:BuyerReference>4711-EINKAUF</cbc:BuyerReference>\n", "")],
        {"BR-DE-15": "error"},
    ),
    "zahlbetrag_falsch": (
        "rechnung_380_skonto.xml",
        [
            (
                '<cbc:PayableAmount currencyID="EUR">1550.42',
                '<cbc:PayableAmount currencyID="EUR">1550.43',
            )
        ],
        {"BR-CO-16": "error"},
    ),
    "skonto_ohne_zeilenumbruch": (
        "rechnung_380_skonto.xml",
        [
            (
                "#SKONTO#TAGE=14#PROZENT=2.00#\n</cbc:Note>",
                "#SKONTO#TAGE=14#PROZENT=2.00#</cbc:Note>",
            )
        ],
        {"BR-DE-18": "error"},
    ),
    "skonto_format": (
        "rechnung_380_skonto.xml",
        [("#SKONTO#TAGE=14#PROZENT=2.00#", "#SKONTO#TAGE=14#PROZENT=2#")],
        {"BR-DE-18": "error"},
    ),
    "iban_pruefziffer": (
        "rechnung_380_skonto.xml",
        [("<cbc:ID>DE02120300000000202051</cbc:ID>", "<cbc:ID>DE02120300000000202052</cbc:ID>")],
        {"BR-DE-19": "warning"},
    ),
    "steuerbetrag_falsch": (
        "rechnung_380_skonto.xml",
        [
            ('<cbc:TaxAmount currencyID="EUR">244.42', '<cbc:TaxAmount currencyID="EUR">247.17'),
            ('<cbc:TaxAmount currencyID="EUR">242.25', '<cbc:TaxAmount currencyID="EUR">245.00'),
            (
                '<cbc:TaxInclusiveAmount currencyID="EUR">1550.42',
                '<cbc:TaxInclusiveAmount currencyID="EUR">1553.17',
            ),
            (
                '<cbc:PayableAmount currencyID="EUR">1550.42',
                '<cbc:PayableAmount currencyID="EUR">1553.17',
            ),
        ],
        {"BR-CO-17": "error", "BR-S-09": "error"},
    ),
    "positionssumme_falsch": (
        "rechnung_380_skonto.xml",
        [
            (
                '<cbc:LineExtensionAmount currencyID="EUR">1250.00',
                '<cbc:LineExtensionAmount currencyID="EUR">1249.00',
            )
        ],
        {"BR-CO-10": "error", "BR-S-08": "error", "PEPPOL-EN16931-R120": "warning"},
    ),
    "ohne_verkaeuferkontakt": (
        "rechnung_380_skonto.xml",
        [
            (
                """      <cac:Contact>
        <cbc:Name>Buchhaltung</cbc:Name>
        <cbc:Telephone>+49 711 123456</cbc:Telephone>
        <cbc:ElectronicMail>rechnung@beispiel-maschinenbau.de</cbc:ElectronicMail>
      </cac:Contact>
""",
                "",
            )
        ],
        {"BR-DE-2": "error"},
    ),
    "korrektur_ohne_bezug": (
        "korrektur_384.xml",
        [
            (
                """  <cac:BillingReference>
    <cac:InvoiceDocumentReference>
      <cbc:ID>VR26-000123</cbc:ID>
      <cbc:IssueDate>2026-10-19</cbc:IssueDate>
    </cac:InvoiceDocumentReference>
  </cac:BillingReference>
""",
                "",
            )
        ],
        {"BR-DE-26": "warning"},
    ),
    "zeitraum_vertauscht": (
        "behoerde_leitweg_id.xml",
        [("<cbc:EndDate>2026-10-15</cbc:EndDate>", "<cbc:EndDate>2026-09-15</cbc:EndDate>")],
        {"BR-29": "error"},
    ),
    "ueberweisung_ohne_iban": (
        "rechnung_380_skonto.xml",
        [
            (
                """    <cac:PayeeFinancialAccount>
      <cbc:ID>DE02120300000000202051</cbc:ID>
      <cbc:Name>Beispiel Maschinenbau GmbH</cbc:Name>
      <cac:FinancialInstitutionBranch>
        <cbc:ID>BYLADEM1001</cbc:ID>
      </cac:FinancialInstitutionBranch>
    </cac:PayeeFinancialAccount>
""",
                "",
            )
        ],
        {"BR-61": "error", "BR-DE-23-a": "error", "BR-DE-19": "warning"},
    ),
    "artikelkennung_ohne_schema": (
        "rechnung_380_skonto.xml",
        [('<cbc:ID schemeID="0160">4012345000016</cbc:ID>', "<cbc:ID>4012345000016</cbc:ID>")],
        {"BR-64": "error"},
    ),
    "behoerde_ohne_endpunkt": (
        "behoerde_leitweg_id.xml",
        [('      <cbc:EndpointID schemeID="0204">04011000-12345-03</cbc:EndpointID>\n', "")],
        {"PEPPOL-EN16931-R010": "error"},
    ),
}


def decoded(path):
    return decode(path.read_bytes())


def variant_bytes(name):
    fixture, replacements, _ = VARIANTS[name]
    text = (NAV / fixture).read_text(encoding="utf-8")
    for old, new in replacements:
        assert old in text, name
        text = text.replace(old, new)
    return text.encode("utf-8")


@pytest.mark.parametrize(
    ("data", "code"),
    [
        (
            b'<?xml version="1.0"?><!DOCTYPE l [<!ENTITY a "aaaa"><!ENTITY b "&a;&a;&a;">]><Invoice>&b;</Invoice>',
            "EINVOICE_UNSAFE_XML",
        ),
        (
            b'<?xml version="1.0"?><!DOCTYPE x SYSTEM "file:///etc/passwd"><x/>',
            "EINVOICE_UNSAFE_XML",
        ),
        (
            '<?xml version="1.0" encoding="UTF-16"?><!DOCTYPE x [<!ENTITY a "b">]><x/>'.encode(
                "utf-16"
            ),
            "EINVOICE_UNSAFE_XML",
        ),
        (b"Rechnung 4711", "EINVOICE_INVALID_XML"),
        (
            b'<Order xmlns="urn:oasis:names:specification:ubl:schema:xsd:Order-2"/>',
            "EINVOICE_NOT_RECOGNISED",
        ),
        (
            b'<rsm:CrossIndustryInvoice xmlns:rsm="urn:un:unece:uncefact:data:standard:CrossIndustryInvoice:100"/>',
            "EINVOICE_FORMAT_UNSUPPORTED",
        ),
        (b"%PDF-1.7\n...", "EINVOICE_FORMAT_UNSUPPORTED"),
    ],
)
def test_refused_input(data, code):
    with pytest.raises(AppError) as exc:
        decode(data)
    assert exc.value.code == code


def test_size_limit():
    with pytest.raises(AppError) as exc:
        decode(INVOICE, max_bytes=1000)
    assert exc.value.code == "EINVOICE_TOO_LARGE"


def test_peppol_sbdh_wrapper():
    body = INVOICE.split(b"?>", 1)[1]
    wrapped = (
        b'<?xml version="1.0" encoding="UTF-8"?><StandardBusinessDocument '
        b'xmlns="http://www.unece.org/cefact/namespaces/StandardBusinessDocumentHeader">'
        b"<StandardBusinessDocumentHeader><HeaderVersion>1.0</HeaderVersion></StandardBusinessDocumentHeader>"
        + body
        + b"</StandardBusinessDocument>"
    )
    result = decode(wrapped)
    assert result.invoice.invoice_number == "VR26-000123" and result.findings == []


def test_elements_outside_the_model_are_reported():
    data = INVOICE.replace(
        b"  <cbc:CustomizationID>",
        b'  <ext:UBLExtensions xmlns:ext="urn:oasis:names:specification:ubl:schema:xsd:CommonExtensionComponents-2">'
        b"<ext:UBLExtension><ext:ExtensionContent/></ext:UBLExtension></ext:UBLExtensions>\n"
        b"  <cbc:UBLVersionID>2.1</cbc:UBLVersionID>\n  <cbc:CustomizationID>",
        1,
    )
    data = data.replace(
        b"<cbc:PaymentMeansCode>58</cbc:PaymentMeansCode>",
        b"<cbc:PaymentMeansCode>58</cbc:PaymentMeansCode><cbc:PaymentChannelCode>IBAN</cbc:PaymentChannelCode>",
    )
    result = decode(data)
    unmapped = sorted(f.message.split()[1] for f in result.findings if f.rule == "DEC-UNMAPPED")
    assert unmapped == [
        "/ubl:Invoice/cac:PaymentMeans/cbc:PaymentChannelCode",
        "/ubl:Invoice/cbc:UBLVersionID",
        "/ubl:Invoice/ext:UBLExtensions",
    ]
    assert all(f.severity == "info" for f in result.findings)


def test_faulty_values_do_not_stop_decoding():
    data = (
        INVOICE.replace(
            b"<cbc:IssueDate>2026-10-19</cbc:IssueDate>",
            b"<cbc:IssueDate>19.10.2026</cbc:IssueDate>",
        )
        .replace(
            b'<cbc:PriceAmount currencyID="EUR">125.00', b'<cbc:PriceAmount currencyID="EUR">125,00'
        )
        .replace(b'<cbc:Amount currencyID="EUR">25.00', b'<cbc:Amount currencyID="USD">25.00')
    )
    result = decode(data)
    assert {"BR-TMP-6", "DEC-NUMBER", "DEC-CURRENCY", "BR-03", "BR-26"} <= {
        f.rule for f in result.findings
    }
    assert result.invoice.issue_date is None and result.invoice.invoice_number == "VR26-000123"
    assert result.invoice.lines[0].price_details.item_net_price is None


@pytest.mark.parametrize("path", SUITE, ids=lambda p: p.name)
def test_suite_like_validator(path):
    expected = RESULTS[path.parent][path.name]
    assert expected["assessment"] == "accept"
    result = decoded(path)
    jsonschema.Draft202012Validator(json_schema()).validate(to_dict(result))
    assert {f.rule: f.severity for f in result.findings} == {
        rule: LEVEL[level]
        for rule, level in expected["messages"].items()
        if rule not in NOT_CHECKED
    }
    assert len(result.invoice.lines) == len(
        [el for el in parse(path).getroot() if el.tag in LINE_TAGS]
    )
    assert result.invoice.totals.amount_due_for_payment is not None
    assert result.decoder.specification.startswith("XRechnung 3.0")


@pytest.mark.parametrize("name", sorted(VARIANTS))
def test_faulty_variant_like_validator(name):
    result = decode(variant_bytes(name))
    assert {f.rule: f.severity for f in result.findings if f.severity != "info"} == VARIANTS[name][
        2
    ]


def test_specification_flags():
    ext = decoded(KOSIT / "04.01a-INVOICE_ubl.xml").decoder
    assert (
        ext.is_xrechnung_extension
        and not ext.is_cvd
        and ext.specification == "XRechnung 3.0 Extension"
    )
    cvd = decoded(KOSIT / "02.01a-cvd_INVOICE_ubl.xml").decoder
    assert (
        cvd.is_cvd
        and not cvd.is_xrechnung_extension
        and cvd.specification == "XRechnung 3.0 CVD 0.9"
    )
    std = decoded(KOSIT / "01.01a-INVOICE_ubl.xml").decoder
    assert (std.specification, std.xrechnung_version, std.is_cvd, std.is_xrechnung_extension) == (
        "XRechnung 3.0",
        "3.0",
        False,
        False,
    )


def test_schema_carries_business_terms():
    defs = json_schema()["$defs"]
    invoice = defs["Invoice"]["properties"]
    assert (invoice["invoice_number"]["x-bt"], invoice["invoice_number"]["x-term-de"]) == (
        "BT-1",
        "Rechnungsnummer",
    )
    assert invoice["buyer_reference"]["x-cardinality"] == "1..1"
    assert invoice["lines"]["x-bt"] == "BG-25"
    assert defs["InvoiceLine"]["properties"]["sub_lines"]["x-bt"] == "BG-DEX-01"
    assert defs["Totals"]["properties"]["amount_due_for_payment"]["anyOf"][0] == {
        "type": "string",
        "pattern": r"^-?[0-9]+(\.[0-9]+)?$",
    }
    assert all(definition.get("additionalProperties") is False for definition in defs.values())


def test_decimals_are_fixed_point_strings():
    price = PriceDetails(
        item_net_price=D("0.0000001"),
        item_gross_price=D("158.125"),
        item_price_base_quantity=D("1E+2"),
    )
    assert price.model_dump(mode="json", exclude_none=True) == {
        "item_net_price": "0.0000001",
        "item_gross_price": "158.125",
        "item_price_base_quantity": "100",
    }


def test_comprehensive_header_and_references():
    inv = decoded(KOSIT / "01.01_comprehensive_test_ubl.xml").invoice
    assert inv.invoice_number == "1234567"
    assert inv.issue_date == date(2018, 4, 13)
    assert inv.type_code == "380"
    assert (inv.currency_code, inv.vat_accounting_currency_code) == ("EUR", "GBP")
    assert inv.vat_point_date == date(2018, 4, 13)
    assert inv.payment_due_date == date(2018, 4, 13)
    assert inv.buyer_reference == "90000000-03083-72"
    assert inv.project_reference == "PR12345678"
    assert inv.contract_reference == "0000000752"
    assert inv.purchase_order_reference == "65002278"
    assert inv.sales_order_reference == "ABC123456789"
    assert inv.receiving_advice_reference == "RAR123456789"
    assert inv.despatch_advice_reference == "DAR123456789"
    assert inv.tender_or_lot_reference == "ANG987654321"
    assert inv.invoiced_object_identifier.value == "OK987654321"
    assert inv.buyer_accounting_reference == "Buchungscode1"
    assert inv.payment_terms.note.startswith("Beschreibung 1:")
    assert [(n.subject_code, n.text) for n in inv.notes] == [
        ("AAC", "Invoice Note Description"),
        ("AAC", "Invoice Note Description 2"),
    ]
    assert (
        inv.process_control.business_process_type == "urn:fdc:peppol.eu:2017:poacc:billing:01:1.0"
    )
    assert [(r.reference, r.issue_date) for r in inv.preceding_invoice_references] == [
        ("PIR1234567890", date(2018, 2, 4)),
        ("PIR0987654321", date(2018, 3, 5)),
    ]


def test_comprehensive_parties():
    inv = decoded(KOSIT / "01.01_comprehensive_test_ubl.xml").invoice
    s = inv.seller
    assert (s.name, s.trading_name) == ("[Seller name]", "[Seller trading name]")
    assert [(i.value, i.scheme_id) for i in s.identifiers] == [("987654321", "0088")]
    assert (s.legal_registration_identifier.value, s.legal_registration_identifier.scheme_id) == (
        "123456789",
        "0088",
    )
    assert (s.vat_identifier, s.tax_registration_identifier) == ("ATU123456789", "123/456/789")
    assert s.additional_legal_information.startswith("Amtsgericht")
    assert (s.electronic_address.value, s.electronic_address.scheme_id) == (
        "rechnungsausgang@test.com",
        "EM",
    )
    a = s.postal_address
    assert (
        a.address_line_1,
        a.address_line_2,
        a.address_line_3,
        a.city,
        a.post_code,
        a.country_subdivision,
        a.country_code,
    ) == (
        "[Seller address line 1]",
        "[Seller address line 2]",
        "[Seller address line 3]",
        "[Seller city]",
        "12345",
        "Bayern",
        "DE",
    )
    assert (s.contact.contact_point, s.contact.telephone, s.contact.email) == (
        "Tim Tester",
        "012 3456789",
        "tim.tester@test.com",
    )

    b = inv.buyer
    assert (b.name, b.trading_name) == ("[Buyer trading name]", "[Buyer name]")
    assert b.identifier.value == "138"
    assert (b.legal_registration_identifier.value, b.legal_registration_identifier.scheme_id) == (
        "90000000-03083-72",
        "0204",
    )
    assert b.vat_identifier == "DE12345ABC"
    assert b.electronic_address.scheme_id == "EM"
    assert (b.contact.contact_point, b.contact.telephone) == ("Tina Tester", "0800 123456")

    assert (inv.payee.name, inv.payee.identifier.value) == ("[Payee name]", "74")
    rep = inv.seller_tax_representative
    assert (rep.name, rep.vat_identifier, rep.postal_address.country_code) == (
        "[Seller tax representative name]",
        "DE124567",
        "DE",
    )

    d = inv.delivery
    assert d.deliver_to_party_name == "[Deliver to party name]"
    assert d.deliver_to_location_identifier.value == "68"
    assert d.actual_delivery_date == date(2018, 4, 13)
    assert (d.invoicing_period.start_date, d.invoicing_period.end_date) == (
        date(2018, 4, 13),
        date(2018, 4, 13),
    )
    assert (d.deliver_to_address.address_line_2, d.deliver_to_address.address_line_3) == (
        "4. OG",
        "More Details",
    )


def test_comprehensive_payment_allowances_totals():
    result = decoded(KOSIT / "01.01_comprehensive_test_ubl.xml")
    inv = result.invoice
    pi = inv.payment_instructions
    assert (pi.payment_means_type_code, pi.payment_means_text, pi.remittance_information) == (
        "58",
        "[Payment means text]",
        "Deb. 12345 / Fact. 9876543",
    )
    assert [
        (t.account_identifier, t.account_name, t.service_provider_identifier)
        for t in pi.credit_transfers
    ] == [
        ("DE79000000001234567890", "[Payment account name]", "[BIC]"),
        ("DE16000000002345678901", "[Payment account name 2]", "[BIC]"),
    ]
    assert [f for f in result.findings if f.rule == "DEC-PAYMENT-MEANS"] == []

    assert [
        (
            a.amount,
            a.base_amount,
            a.percentage,
            a.vat_category_code,
            a.vat_rate,
            a.reason,
            a.reason_code,
        )
        for a in inv.document_level_allowances
    ][0] == (D("10"), D("100"), D("10"), "E", D("0"), "Fixed long term", "102")
    assert [c.reason for c in inv.document_level_charges] == ["Testing", "Testing 2"]

    t = inv.totals
    assert (
        t.sum_of_invoice_line_net_amount,
        t.sum_of_allowances_on_document_level,
        t.sum_of_charges_on_document_level,
        t.invoice_total_amount_without_vat,
        t.invoice_total_vat_amount,
        t.invoice_total_vat_amount_in_accounting_currency,
        t.invoice_total_amount_with_vat,
        t.paid_amount,
        t.amount_due_for_payment,
    ) == (
        D("10781.25"),
        D("20"),
        D("20"),
        D("10781.25"),
        D("2048.44"),
        D("2048.44"),
        D("12829.69"),
        D("0"),
        D("12829.69"),
    )
    assert [
        (v.category_code, v.rate, v.taxable_amount, v.tax_amount, v.exemption_reason_code)
        for v in inv.vat_breakdown
    ] == [
        ("S", D("19"), D("10781.25"), D("2048.44"), None),
        ("E", D("0"), D("0"), D("0"), "VATEX-EU-132-1A"),
    ]

    docs = inv.supporting_documents
    assert [d.reference for d in docs] == ["01_15_Anhang_01.pdf", "01_15_Anhang_02.pdf"]
    att = docs[0].attached_document
    assert (att.mime_code, att.filename, docs[0].external_location) == (
        "application/pdf",
        "01_15_Anhang_01.pdf",
        "https://xeinkauf.de/xrechnung/",
    )
    assert att.size_bytes > 100_000 and att.content_base64.startswith("JVBER")


def test_comprehensive_line():
    line = decoded(KOSIT / "01.01_comprehensive_test_ubl.xml").invoice.lines[0]
    assert (
        line.identifier,
        line.invoiced_quantity,
        line.invoiced_quantity_unit_code,
        line.net_amount,
    ) == ("1", D("30"), "XPP", D("4743.75"))
    assert line.note.startswith("Die letzte Lieferung")
    assert (line.object_identifier.value, line.object_identifier.scheme_id) == (
        "ANG987654321",
        "ABZ",
    )
    assert line.purchase_order_line_reference == "6171175.1"
    assert line.buyer_accounting_reference == "Konto 1"
    assert line.period.start_date == date(2018, 4, 13)
    assert [a.reason for a in line.allowances] == ["Fixed long term", "Fixed long term 2"]
    assert [c.reason for c in line.charges] == ["Testing", "Testing 2"]
    p = line.price_details
    assert (
        p.item_net_price,
        p.item_price_discount,
        p.item_gross_price,
        p.item_price_base_quantity,
        p.item_price_base_quantity_unit_code,
    ) == (D("158.125"), D("10"), D("168.125"), D("1"), "XPP")
    assert (line.vat.category_code, line.vat.rate) == ("S", D("19"))
    i = line.item
    assert (i.name, i.description, i.sellers_identifier, i.buyers_identifier) == (
        "Beratung",
        "Anforderungsmanagement",
        "1034",
        "5034",
    )
    assert (i.standard_identifier.value, i.standard_identifier.scheme_id, i.country_of_origin) == (
        "123456789",
        "0088",
        "DE",
    )
    assert [(c.value, c.scheme_id, c.scheme_version_id) for c in i.classification_identifiers][
        0
    ] == ("0721-880X", "IB", "88")
    assert [(a.name, a.value) for a in i.attributes] == [
        ("[Description]", "[Value]"),
        ("[Description 2]", "[Value 2]"),
    ]


def test_direct_debit_card_rounding():
    dd = decoded(KOSIT / "01.04_comprehensive_test_ubl.xml").invoice.payment_instructions
    assert dd.payment_means_type_code == "59"
    assert (
        dd.direct_debit.mandate_reference,
        dd.direct_debit.creditor_identifier,
        dd.direct_debit.debited_account_identifier,
    ) == (
        "[Mandate Reference Identifier]",
        "[Bank assigned creditor identifier]",
        "DE79000000001234567890",
    )
    card = decoded(KOSIT / "03.02a-INVOICE_ubl.xml").invoice.payment_instructions
    assert (
        card.payment_means_type_code,
        card.payment_card.primary_account_number,
        card.payment_card.holder_name,
    ) == ("48", "41234", "[Payment card holder name]")
    assert decoded(KOSIT / "01.17a-INVOICE_ubl.xml").invoice.totals.rounding_amount == D("0.01")


def test_extension_sub_lines_and_third_party_payments():
    inv = decoded(KOSIT / "04.01a-INVOICE_ubl.xml").invoice
    first = inv.lines[0]
    assert first.sub_lines and first.sub_lines[0].identifier == "1 1"
    nested = first.sub_lines[0].sub_lines
    assert [(s.identifier, s.invoiced_quantity, s.net_amount) for s in nested[:2]] == [
        ("1 1 1", D("149"), D("193.70")),
        ("1 1 2", D("32.50"), D("48.75")),
    ]
    payments = decoded(KOSIT / "05.01a-INVOICE_ubl.xml").invoice.third_party_payments
    assert [(p.type, p.amount) for p in payments] == [
        ("MobilesBezahlen", D("19.96")),
        ("MobilesBezahlen", D("10.00")),
    ]
    assert payments[0].description.startswith("Mobiles Bezahlen")


def test_multi_line_skonto():
    terms = decoded(KOSIT / "01.10a-INVOICE_ubl.xml").invoice.payment_terms
    assert [(c.days, c.percent, c.base_amount) for c in terms.cash_discounts] == [
        (7, D("2.00"), None),
        (14, D("1.00"), None),
        (30, D("0.00"), None),
    ]
    assert terms.free_text == []


def test_nav_invoice():
    result = decoded(NAV / "rechnung_380_skonto.xml")
    inv = result.invoice
    assert result.findings == []
    assert (inv.invoice_number, inv.type_code, inv.payment_due_date, inv.buyer_reference) == (
        "VR26-000123",
        "380",
        date(2026, 11, 18),
        "4711-EINKAUF",
    )
    assert (inv.seller.name, inv.seller.trading_name, inv.seller.vat_identifier) == (
        "Beispiel Maschinenbau GmbH",
        "Beispiel Maschinenbau",
        "DE123456789",
    )
    assert (inv.seller.electronic_address.value, inv.seller.electronic_address.scheme_id) == (
        "DE123456789",
        "9930",
    )
    assert inv.buyer.identifier.value == "D10000"
    assert inv.notes[0].subject_code == "AAI"
    assert [(c.days, c.percent) for c in inv.payment_terms.cash_discounts] == [(14, D("2.00"))]
    assert inv.payment_terms.free_text == ["14 Tage 2 % Skonto, 30 Tage netto"]
    assert [(c.amount, c.reason_code, c.vat_rate) for c in inv.document_level_charges] == [
        (D("25.00"), "FC", D("19"))
    ]
    assert [(v.rate, v.taxable_amount, v.tax_amount) for v in inv.vat_breakdown] == [
        (D("19"), D("1275.00"), D("242.25")),
        (D("7"), D("31.00"), D("2.17")),
    ]
    assert inv.lines[0].item.standard_identifier.scheme_id == "0160"
    data = to_dict(result)
    assert data["invoice"]["totals"]["amount_due_for_payment"] == "1550.42"
    assert data["invoice"]["vat_breakdown"][0]["rate"] == "19"


def test_nav_credit_note():
    result = decoded(NAV / "gutschrift_381.xml")
    inv = result.invoice
    assert result.findings == []
    assert result.decoder.document_kind == "CreditNote"
    assert (inv.invoice_number, inv.type_code) == ("VG26-000045", "381")
    assert inv.payment_due_date == date(2026, 10, 31)
    assert inv.project_reference == "PRJ-2026-07"
    assert inv.supporting_documents == []
    assert [(r.reference, r.issue_date) for r in inv.preceding_invoice_references] == [
        ("VR26-000123", date(2026, 10, 19))
    ]
    line = inv.lines[0]
    assert (line.invoiced_quantity, line.net_amount) == (D("2"), D("250.00"))
    assert inv.totals.amount_due_for_payment == D("297.50")


def test_nav_public_authority():
    result = decoded(NAV / "behoerde_leitweg_id.xml")
    inv = result.invoice
    assert result.findings == []
    assert inv.buyer_reference == "04011000-12345-03"
    assert (inv.buyer.electronic_address.value, inv.buyer.electronic_address.scheme_id) == (
        "04011000-12345-03",
        "0204",
    )
    assert inv.buyer.vat_identifier is None
    assert inv.contract_reference == "RV-2025-118"
    assert (inv.delivery.invoicing_period.start_date, inv.delivery.invoicing_period.end_date) == (
        date(2026, 10, 1),
        date(2026, 10, 15),
    )
    assert inv.payment_terms.cash_discounts == [] and inv.payment_terms.free_text == [
        "Zahlbar innerhalb von 30 Tagen ohne Abzug."
    ]


def test_nav_corrected_invoice():
    result = decoded(NAV / "korrektur_384.xml")
    inv = result.invoice
    assert result.findings == []
    assert inv.type_code == "384"
    assert [(r.reference, r.issue_date) for r in inv.preceding_invoice_references] == [
        ("VR26-000123", date(2026, 10, 19))
    ]
    assert inv.notes[0].subject_code is None and inv.notes[0].text.startswith(
        "Korrigierte Rechnung"
    )
