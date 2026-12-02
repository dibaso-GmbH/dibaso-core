"""create party bank accounts tables

Revision ID: 20260226_0003
Revises: 20260226_0002
Create Date: 2026-02-26 16:00:00
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "20260226_0003"
down_revision = "20260226_0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "bank_account",
        sa.Column("tenant_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("bank_account_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("country_code", sa.String(length=2), nullable=False),
        sa.Column("currency_code", sa.String(length=3), nullable=True),
        sa.Column("iban_normalized", sa.Text(), nullable=True),
        sa.Column("iban_masked", sa.Text(), nullable=False),
        sa.Column("iban_hash", sa.String(length=64), nullable=True),
        sa.Column("iban_last4", sa.String(length=4), nullable=True),
        sa.Column("swift_bic", sa.String(length=11), nullable=True),
        sa.Column("bank_name_input", sa.Text(), nullable=True),
        sa.Column("bank_name_verified", sa.Text(), nullable=True),
        sa.Column("account_holder_name_input", sa.Text(), nullable=True),
        sa.Column("account_holder_name_verified", sa.Text(), nullable=True),
        sa.Column("validation_status", sa.Text(), nullable=False, server_default="PENDING"),
        sa.Column("validation_source", sa.Text(), nullable=True),
        sa.Column("validated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.PrimaryKeyConstraint("tenant_id", "bank_account_id"),
        schema="mdm",
    )
    op.create_index(
        "uq_bank_account_iban_hash",
        "bank_account",
        ["tenant_id", "iban_hash"],
        unique=True,
        schema="mdm",
        postgresql_where=sa.text("iban_hash IS NOT NULL"),
    )

    op.create_table(
        "party_bank_account",
        sa.Column("tenant_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("party_bank_account_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("party_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("bank_account_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("role_scope", sa.Text(), nullable=False),
        sa.Column("usage_type", sa.Text(), nullable=False),
        sa.Column("is_default", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("priority", sa.Integer(), nullable=False, server_default="100"),
        sa.Column("active_from", sa.Date(), nullable=False, server_default=sa.func.current_date()),
        sa.Column("active_to", sa.Date(), nullable=True),
        sa.Column("display_label", sa.Text(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.PrimaryKeyConstraint("tenant_id", "party_bank_account_id"),
        schema="mdm",
    )
    op.create_index(
        "uq_party_bank_account_default",
        "party_bank_account",
        ["tenant_id", "party_id", "role_scope", "usage_type"],
        unique=True,
        schema="mdm",
        postgresql_where=sa.text("is_default = true"),
    )

    op.create_table(
        "direct_debit_mandate",
        sa.Column("tenant_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("mandate_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("party_bank_account_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("scheme", sa.Text(), nullable=False),
        sa.Column("mandate_reference", sa.Text(), nullable=False),
        sa.Column("creditor_identifier", sa.Text(), nullable=True),
        sa.Column("signed_on", sa.Date(), nullable=True),
        sa.Column("valid_from", sa.Date(), nullable=True),
        sa.Column("valid_to", sa.Date(), nullable=True),
        sa.Column("status", sa.Text(), nullable=False, server_default="DRAFT"),
        sa.Column("signed_artifact_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("last_used_on", sa.Date(), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.PrimaryKeyConstraint("tenant_id", "mandate_id"),
        schema="mdm",
    )

    op.create_table(
        "payment_provider_link",
        sa.Column("tenant_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("provider_link_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("party_bank_account_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("provider", sa.Text(), nullable=False),
        sa.Column("provider_account_id", sa.Text(), nullable=True),
        sa.Column("provider_customer_id", sa.Text(), nullable=True),
        sa.Column("provider_payment_method_id", sa.Text(), nullable=True),
        sa.Column("merchant_id", sa.Text(), nullable=True),
        sa.Column("network_reference_mode", sa.Text(), nullable=True),
        sa.Column("statement_source_type", sa.Text(), nullable=False, server_default="PSP_API"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.PrimaryKeyConstraint("tenant_id", "provider_link_id"),
        schema="mdm",
    )

    op.create_table(
        "bank_reconciliation_profile",
        sa.Column("tenant_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("reconciliation_profile_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("party_bank_account_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("provider_link_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("statement_format", sa.Text(), nullable=False),
        sa.Column("statement_account_reference", sa.Text(), nullable=True),
        sa.Column("booking_text_patterns", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column(
            "reference_fields_priority",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
        sa.Column("invoice_reference_mode", sa.Text(), nullable=False, server_default="INVOICE_ID"),
        sa.Column("auto_match_threshold", sa.Numeric(6, 3), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.PrimaryKeyConstraint("tenant_id", "reconciliation_profile_id"),
        schema="mdm",
    )


def downgrade() -> None:
    op.drop_table("bank_reconciliation_profile", schema="mdm")
    op.drop_table("payment_provider_link", schema="mdm")
    op.drop_table("direct_debit_mandate", schema="mdm")
    op.drop_index("uq_party_bank_account_default", table_name="party_bank_account", schema="mdm")
    op.drop_table("party_bank_account", schema="mdm")
    op.drop_index("uq_bank_account_iban_hash", table_name="bank_account", schema="mdm")
    op.drop_table("bank_account", schema="mdm")
