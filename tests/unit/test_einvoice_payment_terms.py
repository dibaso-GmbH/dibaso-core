"""dibaso_einvoice Skonto syntax of XRechnung payment terms (BR-DE-18)."""

from decimal import Decimal as D

from dibaso_einvoice.payment_terms import parse_payment_terms


def rules(findings):
    return [f.rule for f in findings]


def test_single_skonto_line_with_text():
    terms, findings = parse_payment_terms("14 Tage 2 % Skonto\n#SKONTO#TAGE=14#PROZENT=2.00#\n")
    assert findings == []
    assert [(c.days, c.percent, c.base_amount, c.raw) for c in terms.cash_discounts] == [
        (14, D("2.00"), None, "#SKONTO#TAGE=14#PROZENT=2.00#")
    ]
    assert terms.free_text == ["14 Tage 2 % Skonto"]
    assert terms.note == "14 Tage 2 % Skonto\n#SKONTO#TAGE=14#PROZENT=2.00#"


def test_base_amount_and_negative_base_amount():
    terms, findings = parse_payment_terms(
        "#SKONTO#TAGE=7#PROZENT=3.00#BASISBETRAG=1000.00#\n"
        "#SKONTO#TAGE=10#PROZENT=1.50#BASISBETRAG=-50.00#\n"
    )
    assert findings == []
    assert [(c.days, c.percent, c.base_amount) for c in terms.cash_discounts] == [
        (7, D("3.00"), D("1000.00")),
        (10, D("1.50"), D("-50.00")),
    ]


def test_crlf_and_spaces_around_lines():
    terms, findings = parse_payment_terms(
        "  #SKONTO#TAGE=7#PROZENT=2.00#  \r\n#SKONTO#TAGE=14#PROZENT=1.00#\r\n"
    )
    assert findings == []
    assert [c.days for c in terms.cash_discounts] == [7, 14]


def test_missing_final_line_break():
    terms, findings = parse_payment_terms("#SKONTO#TAGE=14#PROZENT=2.00#")
    assert rules(findings) == ["BR-DE-18"]
    assert "Zeilenumbruch" in findings[0].message
    assert terms.cash_discounts[0].days == 14


def test_free_text_after_skonto_line_needs_no_extra_break():
    _, findings = parse_payment_terms("#SKONTO#TAGE=14#PROZENT=2.00#\nZahlbar sofort")
    assert findings == []


def test_lenient_reading_of_wrong_format():
    terms, findings = parse_payment_terms("#SKONTO#TAGE=14#PROZENT=2,5#\n")
    assert rules(findings) == ["BR-DE-18"]
    assert [(c.days, c.percent) for c in terms.cash_discounts] == [(14, D("2.5"))]


def test_other_hash_lines_are_errors_and_kept_as_text():
    terms, findings = parse_payment_terms("#VERZUG#TAGE=30#PROZENT=5.00#\n")
    assert rules(findings) == ["BR-DE-18"]
    assert terms.cash_discounts == [] and terms.free_text == ["#VERZUG#TAGE=30#PROZENT=5.00#"]


def test_text_only():
    terms, findings = parse_payment_terms("Zahlbar innerhalb von 30 Tagen.")
    assert (
        findings == []
        and terms.cash_discounts == []
        and terms.free_text == ["Zahlbar innerhalb von 30 Tagen."]
    )


def test_further_notes():
    terms, findings = parse_payment_terms(
        "#SKONTO#TAGE=14#PROZENT=2.00#\n", extra_notes=["Zweiter Text"]
    )
    assert rules(findings) == ["DEC-PAYMENT-TERMS"]
    assert terms.free_text == ["Zweiter Text"]
