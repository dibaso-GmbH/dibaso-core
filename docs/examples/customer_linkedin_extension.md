
# Customer LinkedIn Profile URL Extension

This example demonstrates a second prompt-driven dibaso-core extension:

> Add a new internal field called **LinkedIn Profile URL** to customers.

The framework generates:
- metadata patches
- additive SQL migration / Alembic revision
- UI schema diff
- MCP tool diffs
- generated tests
- a zero-downtime delivery pipeline

It is intentionally designed to **coexist** with the customer notes example so developers can see how concurrent extensions are ordered and validated.
