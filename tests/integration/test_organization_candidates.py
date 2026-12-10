"""Organization candidates from Postgres (plan 200 P2): trigram prefilter, VAT ID, one entry per party, and creation with role and shared location."""

import uuid

import pytest
from dibaso_party.organizations import create_organization, find_organizations

pytestmark = pytest.mark.integration

BERLIN = {"street_line": "Hauptstraße 1", "postcode": "10115", "city": "Berlin", "country": "DE"}


@pytest.fixture
async def conn(migrated_pool):
    async with migrated_pool.acquire() as conn:
        yield conn


async def _create(conn, tenant_id, name, vat_id=None, **address):
    return await create_organization(
        conn, tenant_id, name=name, vat_id=vat_id, role_code="SUPPLIER", **{**BERLIN, **address}
    )


async def test_spelling_variant_at_the_same_address_is_the_match(conn):
    tenant_id = uuid.uuid4()
    party_id = await _create(conn, tenant_id, "Muster-Technik GmbH & Co. KG")
    await _create(conn, tenant_id, "Muster Technik Nord GmbH")
    await _create(conn, tenant_id, "Schulz Logistik GmbH")
    found = await find_organizations(
        conn, tenant_id, name="Muster Technik GmbH", vat_id=None, **BERLIN
    )
    assert [(c["party_id"], c["routing"]) for c in found][0] == (party_id, "MATCH")
    assert {c["routing"] for c in found[1:]} == {"REVIEW"}
    assert len(found) == 2


async def test_vat_id_finds_a_renamed_supplier_and_conflicts_exclude(conn):
    tenant_id = uuid.uuid4()
    renamed = await _create(conn, tenant_id, "Alte Firma AG", "DE123456789", city="Hamburg")
    await _create(conn, tenant_id, "Muster Technik GmbH", "DE999999999")
    found = await find_organizations(
        conn, tenant_id, name="Muster Technik GmbH", vat_id="de 123 456 789", **BERLIN
    )
    assert [(c["party_id"], c["reason"]) for c in found] == [(renamed, "vat_id")]


async def test_creation_adds_role_and_shares_the_location(conn):
    tenant_id = uuid.uuid4()
    first = await _create(conn, tenant_id, "Muster GmbH")
    second = await _create(conn, tenant_id, "Anders AG")
    roles = await conn.fetch("SELECT role_code FROM mdm.party_role WHERE tenant_id = $1", tenant_id)
    locations = await conn.fetch(
        "SELECT DISTINCT location_id FROM mdm.party_location WHERE tenant_id = $1 AND party_id = ANY($2::uuid[])",
        tenant_id,
        [uuid.UUID(first), uuid.UUID(second)],
    )
    assert [r["role_code"] for r in roles] == ["SUPPLIER", "SUPPLIER"]
    assert len(locations) == 1
