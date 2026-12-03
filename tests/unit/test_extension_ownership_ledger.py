"""Plan 160 E0 — ownership ledger + signing tests."""

from __future__ import annotations

import pytest
from dibaso_common.errors import AppError
from dibaso_composition.ownership_ledger import OwnershipLedger
from dibaso_composition.signing import (
    canonical_payload,
    generate_keypair,
    sign,
    text_checksum,
    verify,
)


def test_record_and_lookup_owner() -> None:
    ledger = OwnershipLedger()
    ledger.record(
        extension_id="customer-notes",
        extension_version="1.0.0",
        artifact_kind="ui_label",
        artifact_key="customer_notes.field.notes.label",
    )
    assert ledger.owner_of("ui_label", "customer_notes.field.notes.label") == "customer-notes@1.0.0"
    assert len(ledger.rows()) == 1


def test_collision_across_owners_raises() -> None:
    ledger = OwnershipLedger()
    ledger.record(
        extension_id="a",
        extension_version="1.0.0",
        artifact_kind="ui_label",
        artifact_key="x.title",
    )
    with pytest.raises(AppError) as exc:
        ledger.record(
            extension_id="b",
            extension_version="1.0.0",
            artifact_kind="ui_label",
            artifact_key="x.title",
        )
    assert exc.value.code == "EXT_I18N_COLLISION"


def test_remove_owner_drops_rows() -> None:
    ledger = OwnershipLedger()
    ledger.record_many(
        extension_id="customer-notes",
        extension_version="1.0.0",
        artifact_kind="ui_label",
        keys=["customer_notes.a", "customer_notes.b"],
    )
    assert ledger.remove_owner("customer-notes") == 2
    assert ledger.rows() == []


def test_supersede_marks_rows() -> None:
    ledger = OwnershipLedger()
    ledger.record(
        extension_id="old",
        extension_version="1.0.0",
        artifact_kind="capability",
        artifact_key="cap.x",
    )
    moved = ledger.supersede(old_extension_id="old", new_ref="new@2.0.0")
    assert moved == 1
    assert ledger.owner_of("capability", "cap.x") == "new@2.0.0"


def test_signing_roundtrip() -> None:
    priv, pub = generate_keypair()
    checksums = {"migrations/0001.sql": text_checksum("CREATE TABLE x();")}
    sig = sign(priv, "customer-notes", "1.0.0", checksums)
    assert verify(pub, sig, "customer-notes", "1.0.0", checksums)


def test_signature_fails_on_tamper() -> None:
    priv, pub = generate_keypair()
    checksums = {"migrations/0001.sql": text_checksum("CREATE TABLE x();")}
    sig = sign(priv, "customer-notes", "1.0.0", checksums)
    tampered = {"migrations/0001.sql": text_checksum("DROP TABLE x;")}
    assert not verify(pub, sig, "customer-notes", "1.0.0", tampered)


def test_canonical_payload_is_sorted() -> None:
    a = canonical_payload("e", "1.0.0", {"b": "1", "a": "2"})
    b = canonical_payload("e", "1.0.0", {"a": "2", "b": "1"})
    assert a == b
