from __future__ import annotations

from dibaso_common.db.sqlalchemy_core import NAMING_CONVENTION, _info
from sqlalchemy import (
    JSON,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKeyConstraint,
    Index,
    Integer,
    MetaData,
    Numeric,
    PrimaryKeyConstraint,
    String,
    Table,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID

metadata = MetaData(naming_convention=NAMING_CONVENTION)


# ── Shorthand aliases ────────────────────────────────────────────────────────
def _TENANT_ID(desc="Tenant isolation key"):
    return _info(desc)


def _PK_UUID(desc):
    return _info(desc)


def _CREATED_AT():
    return _info("Row creation timestamp")


def _UPDATED_AT():
    return _info("Row last-modified timestamp")


def _STATUS(desc="Lifecycle status"):
    return _info(desc)


# ── PII helper ───────────────────────────────────────────────────────────────
def _PII(desc, **kw):
    return _info(desc, classification="CONFIDENTIAL", **kw)


def _FIN(desc, masking="MASK_LAST4", **kw):
    return _info(desc, classification="FINANCIAL_SENSITIVE", masking=masking, **kw)


# Framework/base examples
platform_tenant = Table(
    "tenant",
    metadata,
    Column(
        "tenant_id",
        UUID(as_uuid=True),
        primary_key=True,
        info=_TENANT_ID("Primary tenant identifier"),
    ),
    Column(
        "tenant_group_id",
        UUID(as_uuid=True),
        nullable=True,
        info=_info("Parent tenant group for multi-org setups"),
    ),
    Column("name", Text, nullable=False, info=_info("Human-readable tenant name")),
    Column(
        "status",
        Text,
        nullable=False,
        server_default="ACTIVE",
        info=_STATUS("Tenant lifecycle status"),
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    schema="platform",
)

# MDM example tables
party = Table(
    "party",
    metadata,
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column("party_id", UUID(as_uuid=True), nullable=False, info=_PII("Party identifier")),
    Column(
        "party_type",
        Text,
        nullable=False,
        info=_PII("Party type discriminator (PERSON/ORGANIZATION)"),
    ),
    Column(
        "dedupe_status",
        Text,
        nullable=False,
        server_default="UNVERIFIED",
        info=_PII("Deduplication verification status"),
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    PrimaryKeyConstraint("tenant_id", "party_id"),
    CheckConstraint("party_type IN ('PERSON','ORGANIZATION')", name="party_type_valid"),
    schema="mdm",
)

person = Table(
    "person",
    metadata,
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column("party_id", UUID(as_uuid=True), nullable=False, info=_PII("FK to mdm.party")),
    Column("first_name", Text, nullable=False, info=_PII("Given name")),
    Column("last_name", Text, nullable=False, info=_PII("Family name")),
    Column(
        "full_name_key", Text, nullable=False, info=_PII("Computed canonical name key for dedup")
    ),
    Column(
        "phonetic_tokens",
        ARRAY(Text),
        nullable=False,
        server_default="{}",
        info=_PII("Phonetic token array for GIN search"),
    ),
    # Phonetic / normalization columns added by migration 0007
    Column("title", Text, nullable=True, info=_PII("Salutation or title (Dr., Prof., etc.)")),
    Column(
        "surname_norm", Text, nullable=True, info=_PII("Normalized surname (lowered, stripped)")
    ),
    Column(
        "given_names_norm",
        Text,
        nullable=True,
        info=_PII("Normalized given names (lowered, stripped)"),
    ),
    Column("given_name_tokens", JSON, nullable=True, info=_PII("Tokenized given name variants")),
    Column("surname_cologne", Text, nullable=True, info=_PII("Cologne phonetic code for surname")),
    Column(
        "surname_dm",
        ARRAY(Text),
        nullable=True,
        info=_PII("Daitch-Mokotoff soundex for surname (trigger-gen)"),
    ),
    Column(
        "surname_dmetaphone",
        Text,
        nullable=True,
        info=_PII("Double Metaphone primary for surname (trigger-gen)"),
    ),
    Column(
        "surname_dmetaphone_alt",
        Text,
        nullable=True,
        info=_PII("Double Metaphone secondary for surname (trigger-gen)"),
    ),
    PrimaryKeyConstraint("tenant_id", "party_id"),
    ForeignKeyConstraint(
        ["tenant_id", "party_id"], ["mdm.party.tenant_id", "mdm.party.party_id"], ondelete="CASCADE"
    ),
    schema="mdm",
)
Index("idx_person_name_key", person.c.tenant_id, person.c.full_name_key)
Index("idx_person_phonetic_tokens", person.c.phonetic_tokens, postgresql_using="gin")

organization = Table(
    "organization",
    metadata,
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column("party_id", UUID(as_uuid=True), nullable=False, info=_PII("FK to mdm.party")),
    Column("legal_name", Text, nullable=False, info=_PII("Legal entity name")),
    Column("legal_name_key", Text, nullable=False, info=_PII("Computed canonical legal name key")),
    Column("vat_number", Text, nullable=True, info=_PII("VAT registration number")),
    PrimaryKeyConstraint("tenant_id", "party_id"),
    ForeignKeyConstraint(
        ["tenant_id", "party_id"], ["mdm.party.tenant_id", "mdm.party.party_id"], ondelete="CASCADE"
    ),
    schema="mdm",
)

party_role = Table(
    "party_role",
    metadata,
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column("party_id", UUID(as_uuid=True), nullable=False, info=_PII("FK to mdm.party")),
    Column("role_code", Text, nullable=False, info=_PII("Role code (CUSTOMER, VENDOR, etc.)")),
    Column(
        "valid_from",
        Date,
        nullable=False,
        server_default=func.current_date(),
        info=_PII("Role validity start"),
    ),
    Column("valid_to", Date, nullable=True, info=_PII("Role validity end (null = open-ended)")),
    PrimaryKeyConstraint("tenant_id", "party_id", "role_code", "valid_from"),
    ForeignKeyConstraint(
        ["tenant_id", "party_id"], ["mdm.party.tenant_id", "mdm.party.party_id"], ondelete="CASCADE"
    ),
    schema="mdm",
)

location = Table(
    "location",
    metadata,
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column("location_id", UUID(as_uuid=True), nullable=False, info=_PII("Location identifier")),
    Column("country_code", Text, nullable=False, info=_PII("ISO 3166-1 alpha-2 country code")),
    Column("postal_code", Text, nullable=False, info=_PII("Postal/ZIP code")),
    Column("city", Text, nullable=False, info=_PII("City name")),
    Column("street_line", Text, nullable=False, info=_PII("Street address line")),
    Column(
        "normalized_json",
        JSONB,
        nullable=False,
        info=_PII("Normalized address JSON from postal pipeline"),
    ),
    Column(
        "address_hash",
        Text,
        nullable=False,
        info=_PII("SHA-256 hash of normalized address for dedup"),
    ),
    Column(
        "norm_version",
        Integer,
        nullable=True,
        server_default="1",
        info=_info("Normalization pipeline version"),
    ),  # migration 0010
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    PrimaryKeyConstraint("tenant_id", "location_id"),
    UniqueConstraint("tenant_id", "address_hash"),
    schema="mdm",
)
Index("idx_location_address_hash", location.c.tenant_id, location.c.address_hash)

party_location = Table(
    "party_location",
    metadata,
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column("party_id", UUID(as_uuid=True), nullable=False, info=_PII("FK to mdm.party")),
    Column("location_id", UUID(as_uuid=True), nullable=False, info=_PII("FK to mdm.location")),
    Column(
        "valid_from",
        Date,
        nullable=False,
        server_default=func.current_date(),
        info=_PII("Assignment validity start"),
    ),
    Column(
        "valid_to", Date, nullable=True, info=_PII("Assignment validity end (null = open-ended)")
    ),
    PrimaryKeyConstraint("tenant_id", "party_id", "location_id", "valid_from"),
    ForeignKeyConstraint(
        ["tenant_id", "party_id"], ["mdm.party.tenant_id", "mdm.party.party_id"], ondelete="CASCADE"
    ),
    ForeignKeyConstraint(
        ["tenant_id", "location_id"],
        ["mdm.location.tenant_id", "mdm.location.location_id"],
        ondelete="CASCADE",
    ),
    schema="mdm",
)

party_relationship = Table(
    "party_relationship",
    metadata,
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column(
        "relationship_id",
        UUID(as_uuid=True),
        nullable=False,
        info=_PII("Relationship record identifier"),
    ),
    Column(
        "from_party_id",
        UUID(as_uuid=True),
        nullable=False,
        info=_PII("Source party of the relationship"),
    ),
    Column(
        "to_party_id",
        UUID(as_uuid=True),
        nullable=False,
        info=_PII("Target party of the relationship"),
    ),
    Column("relationship_type", Text, nullable=False, info=_PII("Relationship type code")),
    Column(
        "valid_from",
        Date,
        nullable=False,
        server_default=func.current_date(),
        info=_PII("Relationship validity start"),
    ),
    Column(
        "valid_to", Date, nullable=True, info=_PII("Relationship validity end (null = open-ended)")
    ),
    PrimaryKeyConstraint("tenant_id", "relationship_id"),
    schema="mdm",
)

customer_profile_ext = Table(
    "customer_profile_ext",
    metadata,
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column("party_id", UUID(as_uuid=True), nullable=False, info=_PII("FK to mdm.party")),
    Column("customer_no", Text, nullable=False, info=_PII("Human-readable customer number")),
    Column(
        "delivery_instructions", Text, nullable=True, info=_PII("Default delivery instructions")
    ),
    Column(
        "notes",
        Text,
        nullable=True,
        info=_PII("Free-text notes (extension-added)", owner_kind="extension"),
    ),
    Column(
        "linkedin_profile_url",
        Text,
        nullable=True,
        info=_PII("LinkedIn profile URL (extension-added)", owner_kind="extension"),
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    Column(
        "updated_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_UPDATED_AT(),
    ),
    PrimaryKeyConstraint("tenant_id", "party_id"),
    UniqueConstraint("tenant_id", "customer_no"),
    ForeignKeyConstraint(
        ["tenant_id", "party_id"], ["mdm.party.tenant_id", "mdm.party.party_id"], ondelete="CASCADE"
    ),
    schema="mdm",
)


bank_account = Table(
    "bank_account",
    metadata,
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column(
        "bank_account_id",
        UUID(as_uuid=True),
        nullable=False,
        info=_FIN("Bank account identifier", masking="NONE"),
    ),
    Column(
        "country_code",
        String(2),
        nullable=False,
        info=_FIN("ISO 3166-1 alpha-2 country code", masking="NONE"),
    ),
    Column(
        "currency_code",
        String(3),
        nullable=True,
        info=_FIN("ISO 4217 currency code", masking="NONE"),
    ),
    Column(
        "iban_normalized", Text, nullable=True, info=_FIN("Full normalized IBAN", masking="HIDE")
    ),
    Column(
        "iban_masked", Text, nullable=False, info=_FIN("Display-safe masked IBAN", masking="NONE")
    ),
    Column(
        "iban_hash",
        String(64),
        nullable=True,
        info=_FIN("SHA-256 of IBAN for dedup", masking="NONE"),
    ),
    Column(
        "iban_last4", String(4), nullable=True, info=_FIN("Last 4 digits of IBAN", masking="NONE")
    ),
    Column("swift_bic", String(11), nullable=True, info=_FIN("SWIFT/BIC code", masking="NONE")),
    Column("bank_name_input", Text, nullable=True, info=_FIN("Bank name as entered by user")),
    Column("bank_name_verified", Text, nullable=True, info=_FIN("Bank name after verification")),
    Column(
        "account_holder_name_input",
        Text,
        nullable=True,
        info=_FIN("Account holder name as entered", masking="HIDE"),
    ),
    Column(
        "account_holder_name_verified",
        Text,
        nullable=True,
        info=_FIN("Account holder name after verification", masking="HIDE"),
    ),
    Column(
        "validation_status",
        Text,
        nullable=False,
        server_default="PENDING",
        info=_FIN("IBAN validation status", masking="NONE"),
    ),
    Column(
        "validation_source",
        Text,
        nullable=True,
        info=_FIN("Source of IBAN validation", masking="NONE"),
    ),
    Column(
        "validated_at",
        DateTime(timezone=True),
        nullable=True,
        info=_FIN("Timestamp of last validation", masking="NONE"),
    ),
    Column(
        "is_active",
        Integer,
        nullable=False,
        server_default="1",
        info=_FIN("Active flag", masking="NONE"),
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    Column(
        "updated_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_UPDATED_AT(),
    ),
    PrimaryKeyConstraint("tenant_id", "bank_account_id"),
    schema="mdm",
)
Index("idx_bank_account_iban_hash", bank_account.c.tenant_id, bank_account.c.iban_hash)

party_bank_account = Table(
    "party_bank_account",
    metadata,
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column(
        "party_bank_account_id",
        UUID(as_uuid=True),
        nullable=False,
        info=_FIN("Party-bank account link identifier", masking="NONE"),
    ),
    Column(
        "party_id", UUID(as_uuid=True), nullable=False, info=_FIN("FK to mdm.party", masking="NONE")
    ),
    Column(
        "bank_account_id",
        UUID(as_uuid=True),
        nullable=False,
        info=_FIN("FK to mdm.bank_account", masking="NONE"),
    ),
    Column(
        "role_scope",
        Text,
        nullable=False,
        info=_FIN("Account role scope (PAYER, PAYEE, etc.)", masking="NONE"),
    ),
    Column(
        "usage_type",
        Text,
        nullable=False,
        info=_FIN("Usage type (SALARY, VENDOR_PAYMENT, etc.)", masking="NONE"),
    ),
    Column(
        "is_default",
        Integer,
        nullable=False,
        server_default="0",
        info=_FIN("Default account flag", masking="NONE"),
    ),
    Column(
        "priority",
        Integer,
        nullable=False,
        server_default="100",
        info=_FIN("Priority for account selection", masking="NONE"),
    ),
    Column(
        "active_from",
        Date,
        nullable=False,
        server_default=func.current_date(),
        info=_FIN("Link validity start", masking="NONE"),
    ),
    Column("active_to", Date, nullable=True, info=_FIN("Link validity end", masking="NONE")),
    Column("display_label", Text, nullable=True, info=_FIN("User-facing label", masking="NONE")),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    Column(
        "updated_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_UPDATED_AT(),
    ),
    PrimaryKeyConstraint("tenant_id", "party_bank_account_id"),
    schema="mdm",
)

direct_debit_mandate = Table(
    "direct_debit_mandate",
    metadata,
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column(
        "mandate_id",
        UUID(as_uuid=True),
        nullable=False,
        info=_FIN("Mandate identifier", masking="NONE"),
    ),
    Column(
        "party_bank_account_id",
        UUID(as_uuid=True),
        nullable=False,
        info=_FIN("FK to mdm.party_bank_account", masking="NONE"),
    ),
    Column("scheme", Text, nullable=False, info=_FIN("SEPA scheme (CORE, B2B)", masking="NONE")),
    Column("mandate_reference", Text, nullable=False, info=_FIN("Unique mandate reference")),
    Column("creditor_identifier", Text, nullable=True, info=_FIN("Creditor identifier")),
    Column("signed_on", Date, nullable=True, info=_FIN("Date mandate was signed", masking="NONE")),
    Column("valid_from", Date, nullable=True, info=_FIN("Mandate validity start", masking="NONE")),
    Column("valid_to", Date, nullable=True, info=_FIN("Mandate validity end", masking="NONE")),
    Column(
        "status",
        Text,
        nullable=False,
        server_default="DRAFT",
        info=_STATUS("Mandate lifecycle status"),
    ),
    Column(
        "signed_artifact_id",
        UUID(as_uuid=True),
        nullable=True,
        info=_FIN("Reference to signed document artifact", masking="NONE"),
    ),
    Column(
        "last_used_on",
        Date,
        nullable=True,
        info=_FIN("Date of last debit execution", masking="NONE"),
    ),
    Column("notes", Text, nullable=True, info=_FIN("Free-text notes", masking="NONE")),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    Column(
        "updated_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_UPDATED_AT(),
    ),
    PrimaryKeyConstraint("tenant_id", "mandate_id"),
    schema="mdm",
)

payment_provider_link = Table(
    "payment_provider_link",
    metadata,
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column(
        "provider_link_id",
        UUID(as_uuid=True),
        nullable=False,
        info=_FIN("Provider link identifier", masking="NONE"),
    ),
    Column(
        "party_bank_account_id",
        UUID(as_uuid=True),
        nullable=True,
        info=_FIN("FK to mdm.party_bank_account", masking="NONE"),
    ),
    Column(
        "provider",
        Text,
        nullable=False,
        info=_FIN("Payment provider name (Stripe, Mollie, etc.)", masking="NONE"),
    ),
    Column("provider_account_id", Text, nullable=True, info=_FIN("Provider-side account ID")),
    Column("provider_customer_id", Text, nullable=True, info=_FIN("Provider-side customer ID")),
    Column(
        "provider_payment_method_id",
        Text,
        nullable=True,
        info=_FIN("Provider-side payment method ID"),
    ),
    Column("merchant_id", Text, nullable=True, info=_FIN("Merchant identifier")),
    Column(
        "network_reference_mode",
        Text,
        nullable=True,
        info=_FIN("Network reference mode", masking="NONE"),
    ),
    Column(
        "statement_source_type",
        Text,
        nullable=False,
        server_default="PSP_API",
        info=_FIN("Statement ingestion source type", masking="NONE"),
    ),
    Column(
        "is_active",
        Integer,
        nullable=False,
        server_default="1",
        info=_FIN("Active flag", masking="NONE"),
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    Column(
        "updated_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_UPDATED_AT(),
    ),
    PrimaryKeyConstraint("tenant_id", "provider_link_id"),
    schema="mdm",
)

bank_reconciliation_profile = Table(
    "bank_reconciliation_profile",
    metadata,
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column(
        "reconciliation_profile_id",
        UUID(as_uuid=True),
        nullable=False,
        info=_FIN("Reconciliation profile identifier", masking="NONE"),
    ),
    Column(
        "party_bank_account_id",
        UUID(as_uuid=True),
        nullable=True,
        info=_FIN("FK to mdm.party_bank_account", masking="NONE"),
    ),
    Column(
        "provider_link_id",
        UUID(as_uuid=True),
        nullable=True,
        info=_FIN("FK to mdm.payment_provider_link", masking="NONE"),
    ),
    Column(
        "statement_format",
        Text,
        nullable=False,
        info=_FIN("Bank statement format (CAMT053, MT940, etc.)", masking="NONE"),
    ),
    Column(
        "statement_account_reference",
        Text,
        nullable=True,
        info=_FIN("Account reference in bank statements"),
    ),
    Column(
        "booking_text_patterns",
        JSONB,
        nullable=True,
        info=_FIN("Regex patterns for booking text matching", masking="NONE"),
    ),
    Column(
        "reference_fields_priority",
        JSONB,
        nullable=False,
        server_default="[]",
        info=_FIN("Ordered list of reference field priorities", masking="NONE"),
    ),
    Column(
        "invoice_reference_mode",
        Text,
        nullable=False,
        server_default="INVOICE_ID",
        info=_FIN("How invoice references are extracted", masking="NONE"),
    ),
    Column(
        "auto_match_threshold",
        Numeric(6, 3),
        nullable=True,
        info=_FIN("Confidence threshold for auto-matching", masking="NONE"),
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    Column(
        "updated_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_UPDATED_AT(),
    ),
    PrimaryKeyConstraint("tenant_id", "reconciliation_profile_id"),
    schema="mdm",
)

__all__ = [
    "metadata",
    "platform_tenant",
    "party",
    "person",
    "organization",
    "party_role",
    "location",
    "party_location",
    "party_relationship",
    "customer_profile_ext",
    "bank_account",
    "party_bank_account",
    "direct_debit_mandate",
    "payment_provider_link",
    "bank_reconciliation_profile",
]
