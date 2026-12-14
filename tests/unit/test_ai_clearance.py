"""AI data clearance (plan 199 C1, C3): levels per zone, the payload filter, and labels equal in manifest and model."""

import json
from pathlib import Path

import pytest
from dibaso_common.db import metadata
from dibaso_common.security.clearance import ai_level, clear, column_labels
from dibaso_examples.sqlalchemy_models import metadata as example_metadata
from dibaso_query_contracts.models import AiLevel

LABELS = {
    "mdm.person.last_name": ("PERSONAL", "NONE"),
    "mdm.party.party_id": ("INTERNAL", "NONE"),
    "mdm.bank_account.iban_normalized": ("FINANCIAL_SENSITIVE", "HIDE"),
    "collab.comment.body_markdown": ("CONFIDENTIAL", "NONE"),
}
SCHEMA = {
    "type": "object",
    "properties": {
        "matches": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "party_id": {"x-column": "mdm.party.party_id"},
                    "last_name": {"x-column": "mdm.person.last_name"},
                    "iban": {"x-column": "mdm.bank_account.iban_normalized"},
                    "score": {"x-classification": "INTERNAL"},
                },
            },
        },
        "comments": {"type": "array", "items": {"x-column": "collab.comment.body_markdown"}},
        "unknown_column": {"x-column": "mdm.person.shoe_size"},
    },
}
PAYLOAD = {
    "matches": [{"party_id": "p1", "last_name": "Meier", "iban": "DE02", "score": 0.9}],
    "comments": ["call back on Monday"],
    "unknown_column": 43,
    "undeclared": "x",
}


@pytest.mark.parametrize(
    ("classification", "masking", "zone", "level"),
    [
        ("INTERNAL", "NONE", "EXTERNAL", AiLevel.CLEAR),
        ("PERSONAL", "NONE", "EXTERNAL", AiLevel.PLACEHOLDER),
        ("PERSONAL", "NONE", "LOCAL", AiLevel.CLEAR),
        ("CONFIDENTIAL", "NONE", "EXTERNAL", AiLevel.AGGREGATE),
        ("CONFIDENTIAL", "NONE", "LOCAL", AiLevel.CLEAR),
        ("CONFIDENTIAL", "HIDE", "LOCAL", AiLevel.NONE),
        ("HR_SENSITIVE", "NONE", "LOCAL", AiLevel.NONE),
        (None, None, "LOCAL", AiLevel.NONE),
    ],
)
def test_level(classification, masking, zone, level):
    assert ai_level(classification, masking, zone) is level


def test_an_external_model_gets_only_clear_values():
    cleared, columns = clear(PAYLOAD, SCHEMA, LABELS, "EXTERNAL", ())
    assert cleared == {"matches": [{"party_id": "p1", "score": 0.9}]}
    assert columns == {
        "mdm.party.party_id": {"classification": "INTERNAL", "level": "CLEAR", "count": 1},
        ".matches[].score": {"classification": "INTERNAL", "level": "CLEAR", "count": 1},
        "mdm.person.last_name": {"classification": "PERSONAL", "level": "PLACEHOLDER", "count": 1},
        "mdm.bank_account.iban_normalized": {
            "classification": "FINANCIAL_SENSITIVE",
            "level": "NONE",
            "count": 1,
        },
        "collab.comment.body_markdown": {
            "classification": "CONFIDENTIAL",
            "level": "AGGREGATE",
            "count": 1,
        },
        "mdm.person.shoe_size": {"classification": None, "level": "NONE", "count": 1},
        ".undeclared": {"classification": None, "level": "NONE", "count": 1},
    }


def test_a_local_model_reads_everything_but_hidden_and_unlabelled_values():
    cleared, columns = clear(PAYLOAD, SCHEMA, LABELS, "LOCAL", ())
    assert cleared == {
        "matches": [{"party_id": "p1", "last_name": "Meier", "score": 0.9}],
        "comments": ["call back on Monday"],
    }
    assert {c for c, d in columns.items() if d["level"] != "CLEAR"} == {
        "mdm.bank_account.iban_normalized",
        "mdm.person.shoe_size",
        ".undeclared",
    }


def test_a_released_column_is_read_by_an_external_model_unless_hidden():
    cleared, columns = clear(
        PAYLOAD,
        SCHEMA,
        LABELS,
        "EXTERNAL",
        {"mdm.person.last_name", "mdm.bank_account.iban_normalized", "mdm.person.shoe_size"},
    )
    assert cleared == {"matches": [{"party_id": "p1", "last_name": "Meier", "score": 0.9}]}
    assert columns["mdm.person.last_name"] == {
        "classification": "PERSONAL",
        "level": "CLEAR",
        "count": 1,
    }
    assert ai_level("HR_SENSITIVE", "NONE", "EXTERNAL", True) is AiLevel.NONE


def test_null_and_empty_values_pass():
    assert clear({"matches": [], "comments": None}, SCHEMA, LABELS, "EXTERNAL", ()) == (
        {"matches": [], "comments": None},
        {},
    )


def test_labels_come_from_the_column_metadata():
    labels = column_labels(metadata)
    assert labels["platform.environment_reference.value"] == ("CONFIDENTIAL", "HIDE")
    assert labels["workflow.biz_workflow_run.status"] == ("INTERNAL", "NONE")
    assert labels["collab.comment.body_markdown"] == ("CONFIDENTIAL", "NONE")


def test_every_shipped_manifest_states_the_label_of_its_model():
    model = column_labels(example_metadata)
    stated = {
        f"{c['table_fqn']}.{c['column_name']}": (c["classification"], c["default_masking_policy"])
        for path in sorted(Path("examples").glob("*/extension.manifest.json"))
        for c in json.loads(path.read_text())["catalog_metadata"]["columns"]
    }
    assert len(stated) == 74
    assert {column: model.get(column) for column in stated} == stated
