"""Organization keys and scoring (plan 200 P2): legal forms, umlaut spellings, word order, VAT IDs and addresses."""

import pytest
from dibaso_party.scoring import Organization, score_organization
from dibaso_party.text import organization_key, vat_key


@pytest.mark.parametrize(
    ("a", "b"),
    [
        ("Müller & Söhne GmbH & Co. KG", "Mueller und Soehne GmbH"),
        ("Muster-Technik GmbH", "Muster Technik Ges.m.b.H."),
        ("Großhandel Weiß e.K.", "Grosshandel Weiss"),
        ("Bäckerei Schön UG (haftungsbeschränkt)", "Baeckerei Schoen"),
        ("Nestlé S.A.", "Nestle SA"),
        ("Schuster Aktiengesellschaft", "Schuster AG"),
        ("Alpen Treuhand Sàrl", "ALPEN TREUHAND SARL"),
    ],
)
def test_spellings_of_one_company_share_a_key(a, b):
    assert organization_key(a) == organization_key(b)


def test_key_keeps_the_distinguishing_words():
    assert organization_key("Müller & Söhne GmbH & Co. KG") == "MULLER SOHNE"
    assert organization_key("Muster Bau GmbH") != organization_key("Muster Technik GmbH")


def test_vat_key_drops_spaces_and_case():
    assert vat_key("de 123 456 789") == "DE123456789"
    assert vat_key(None) == ""


def _org(name, vat="", postcode="10115", city="Berlin", ref=None):
    return Organization(organization_key(name), vat_key(vat), "DE", postcode, city, ref)


def test_same_vat_id_matches_whatever_the_name():
    match = score_organization(
        _org("Muster GmbH", "DE123456789"), _org("Anders AG", "DE 123456789")
    )
    assert (match.routing, match.reason) == ("MATCH", "vat_id")


def test_different_vat_ids_never_match():
    match = score_organization(
        _org("Muster GmbH", "DE123456789"), _org("Muster GmbH", "DE999999999")
    )
    assert (match.routing, match.reason) == ("NONE", "vat_id_conflict")


@pytest.mark.parametrize(
    ("query", "candidate", "routing"),
    [
        (_org("Muster-Technik GmbH"), _org("Muster Technik GmbH & Co. KG"), "MATCH"),
        (_org("Technik Muster GmbH"), _org("Muster Technik GmbH"), "MATCH"),
        (_org("Muster GmbH", ref="DE:1"), _org("Muster GmbH", city="Potsdam", ref="DE:1"), "MATCH"),
        (
            _org("Muster Technik GmbH"),
            _org("Muster Technik GmbH", "", "80331", "München"),
            "REVIEW",
        ),
        (_org("Muster Tecknik GmbH"), _org("Muster Technik GmbH"), "REVIEW"),
        (_org("Muster Technik Nord GmbH"), _org("Muster Technik GmbH"), "REVIEW"),
        (_org("Muster Technik GmbH"), _org("Schulz Logistik GmbH"), "NONE"),
    ],
)
def test_name_and_address_route(query, candidate, routing):
    assert score_organization(query, candidate).routing == routing
