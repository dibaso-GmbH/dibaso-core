"""Plan 199 C1: ``policy/ai_clearance/clearance.rego`` and ``ai_level`` give the same level for every case.

The Rego side runs when the ``opa`` binary is installed, as for the extension admission policy.
"""

import json
import shutil
import subprocess
from itertools import product
from pathlib import Path

import pytest
from dibaso_common.security.clearance import ai_level
from dibaso_query_contracts.models import FieldClassification, MaskingPolicy

CASES = [
    {"classification": classification, "masking": masking, "zone": zone, "released": released}
    for classification, masking, zone, released in product(
        [*FieldClassification, "UNKNOWN"], MaskingPolicy, ["LOCAL", "EXTERNAL"], [False, True]
    )
]


@pytest.mark.skipif(shutil.which("opa") is None, reason="opa binary not installed")
def test_rego_and_python_agree():
    out = subprocess.run(
        [
            "opa",
            "eval",
            "--format",
            "json",
            "--stdin-input",
            "--data",
            str(Path(__file__).resolve().parents[2] / "policy" / "ai_clearance"),
            "data.ai_clearance.levels",
        ],
        input=json.dumps({"cases": CASES}),
        capture_output=True,
        text=True,
        check=True,
    )
    assert json.loads(out.stdout)["result"][0]["expressions"][0]["value"] == [
        ai_level(**case) for case in CASES
    ]
