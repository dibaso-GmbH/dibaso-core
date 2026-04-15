import uuid

import pytest


@pytest.mark.integration
@pytest.mark.asyncio
async def test_inventory_process_scenario_isolated(pg_env):
    """A minimal, process-oriented inventory scenario.

    This demonstrates the dibaso testing approach:
      - fresh database
      - deterministic seed
      - execute the business process
      - assert final expected state
    """

    tenant_id = uuid.uuid4()
    item_id = "ITEM-001"

    conn = await pg_env.connect()
    try:
        # Apply tenant context first (RLS WITH CHECK requires it for inserts).
        await conn.execute("SELECT set_config('app.tenant_id', $1, true)", str(tenant_id))

        # Tenant row (required for realism; RLS uses app context).
        await conn.execute(
            "INSERT INTO platform.tenant(tenant_id, tenant_group_id, name) VALUES($1, $2, $3)",
            tenant_id,
            uuid.uuid4(),
            "Tenant",
        )

        # Create item.
        await conn.execute(
            "INSERT INTO core.items(tenant_id, item_id, sku, description) VALUES($1, $2, $3, $4)",
            tenant_id,
            item_id,
            "SKU-001",
            "Demo Item",
        )

        # Receive inventory into two warehouses.
        await conn.execute(
            "INSERT INTO core.inventory_ledger(tenant_id, item_id, warehouse_id, quantity) VALUES($1, $2, $3, $4)",
            tenant_id,
            item_id,
            "WH-A",
            10,
        )
        await conn.execute(
            "INSERT INTO core.inventory_ledger(tenant_id, item_id, warehouse_id, quantity) VALUES($1, $2, $3, $4)",
            tenant_id,
            item_id,
            "WH-B",
            5,
        )

        # Pick/consume from WH-A.
        await conn.execute(
            "INSERT INTO core.inventory_ledger(tenant_id, item_id, warehouse_id, quantity) VALUES($1, $2, $3, $4)",
            tenant_id,
            item_id,
            "WH-A",
            -3,
        )

        # Assert final balances.
        rows = await conn.fetch(
            """
            SELECT warehouse_id, SUM(quantity) AS qty
            FROM core.inventory_ledger
            WHERE item_id = $1
            GROUP BY warehouse_id
            ORDER BY warehouse_id
            """,
            item_id,
        )
        balances = {r["warehouse_id"]: float(r["qty"]) for r in rows}
        assert balances == {"WH-A": 7.0, "WH-B": 5.0}

    finally:
        await conn.close()
