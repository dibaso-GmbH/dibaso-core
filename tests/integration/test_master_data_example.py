import uuid

import pytest
from core_api.master_data_example import create_or_merge_contact


@pytest.mark.integration
@pytest.mark.asyncio
async def test_master_data_clean_slate_creates_party_and_location(pg_env):
    tenant_id = uuid.uuid4()
    conn = await pg_env.connect()
    try:
        await conn.execute("SELECT set_config('app.tenant_id', $1, true)", str(tenant_id))
        await conn.execute(
            "INSERT INTO platform.tenant(tenant_id, tenant_group_id, name) VALUES($1, $2, $3)",
            tenant_id,
            uuid.uuid4(),
            "Tenant A",
        )
        result = await create_or_merge_contact(
            conn,
            tenant_id=tenant_id,
            first_name="Rainer",
            last_name="Meyer",
            street_line="Rhonestrasse 14",
            postal_code="1204",
            city="Genf",
            country_code="CH",
        )
        assert result.outcome == "CREATED_NEW_PARTY_NEW_LOCATION"
        assert result.party_id and result.location_id
        count = await conn.fetchval(
            "SELECT count(*) FROM mdm.party WHERE tenant_id = $1", tenant_id
        )
        assert count == 1
    finally:
        await conn.close()


@pytest.mark.xfail(strict=True, reason="_devel/192_address_identity.yaml P2")
@pytest.mark.integration
@pytest.mark.asyncio
async def test_master_data_known_address_links_existing_location(pg_env, seed_place_aliases):
    tenant_id = uuid.uuid4()
    conn = await pg_env.connect()
    try:
        await conn.execute("SELECT set_config('app.tenant_id', $1, true)", str(tenant_id))
        await conn.execute(
            "INSERT INTO platform.tenant(tenant_id, tenant_group_id, name) VALUES($1, $2, $3)",
            tenant_id,
            uuid.uuid4(),
            "Tenant A",
        )
        first = await create_or_merge_contact(
            conn,
            tenant_id=tenant_id,
            first_name="Acme",
            last_name="Corp",
            street_line="Rhonestrasse 14",
            postal_code="1204",
            city="Genf",
            country_code="CH",
        )
        second = await create_or_merge_contact(
            conn,
            tenant_id=tenant_id,
            first_name="Rainer",
            last_name="Meyer",
            street_line="Rue du Rhône 14",
            postal_code="1204",
            city="Genève",
            country_code="CH",
        )
        assert second.outcome == "CREATED_NEW_PARTY_LINKED_EXISTING_LOCATION"
        assert second.location_id == first.location_id
    finally:
        await conn.close()


@pytest.mark.xfail(strict=True, reason="_devel/192_address_identity.yaml P1")
@pytest.mark.integration
@pytest.mark.asyncio
async def test_master_data_similar_name_new_address_requires_review(pg_env, seed_place_aliases):
    tenant_id = uuid.uuid4()
    conn = await pg_env.connect()
    try:
        await conn.execute("SELECT set_config('app.tenant_id', $1, true)", str(tenant_id))
        await conn.execute(
            "INSERT INTO platform.tenant(tenant_id, tenant_group_id, name) VALUES($1, $2, $3)",
            tenant_id,
            uuid.uuid4(),
            "Tenant A",
        )
        first = await create_or_merge_contact(
            conn,
            tenant_id=tenant_id,
            first_name="Reiner",
            last_name="Meier",
            street_line="Bahnhofstrasse 1",
            postal_code="8001",
            city="Zurich",
            country_code="CH",
        )
        assert first.outcome == "CREATED_NEW_PARTY_NEW_LOCATION"
        second = await create_or_merge_contact(
            conn,
            tenant_id=tenant_id,
            first_name="Rainer",
            last_name="Meyer",
            street_line="Rhonestrasse 14",
            postal_code="1204",
            city="Genf",
            country_code="CH",
        )
        assert second.outcome == "POSSIBLE_DUPLICATE_REVIEW_REQUIRED"
        assert second.existing_party_id == first.party_id
    finally:
        await conn.close()


@pytest.mark.xfail(strict=True, reason="_devel/192_address_identity.yaml P2")
@pytest.mark.integration
@pytest.mark.asyncio
async def test_master_data_swiss_acid_test_finds_existing_match(pg_env, seed_place_aliases):
    tenant_id = uuid.uuid4()
    conn = await pg_env.connect()
    try:
        await conn.execute("SELECT set_config('app.tenant_id', $1, true)", str(tenant_id))
        await conn.execute(
            "INSERT INTO platform.tenant(tenant_id, tenant_group_id, name) VALUES($1, $2, $3)",
            tenant_id,
            uuid.uuid4(),
            "Tenant A",
        )
        first = await create_or_merge_contact(
            conn,
            tenant_id=tenant_id,
            first_name="Jean-Luc",
            last_name="Meyer",
            street_line="Rue de Lausanne 15",
            postal_code="1201",
            city="Genève",
            country_code="CH",
        )
        assert first.outcome == "CREATED_NEW_PARTY_NEW_LOCATION"
        second = await create_or_merge_contact(
            conn,
            tenant_id=tenant_id,
            first_name="Jean Luc",
            last_name="Meier",
            street_line="Lausannerstrasse 15",
            postal_code="1201",
            city="Genf",
            country_code="CH",
        )
        assert second.outcome == "EXISTING_MATCH_FOUND"
        assert second.existing_party_id == first.party_id
        assert second.location_id == first.location_id
    finally:
        await conn.close()
