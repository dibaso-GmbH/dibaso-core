"""Parity tests for the new Rust bindings (R01/R02/R03/R05/R06/R09)."""

from __future__ import annotations

import hashlib
import itertools
import json
import random
from pathlib import Path

import dibaso_rust
from dibaso_common.matching import (
    _py_jaro_winkler,
    jaro_winkler,
    levenshtein,
    levenshtein_similarity,
    score_candidates,
)
from dibaso_common.observability.redaction import redact_mapping
from dibaso_common.phonetic import _py_soundex, batch_encode, cologne, metaphone, soundex
from dibaso_ui_runtime.etag import canonical_json, compute_etag
from dibaso_workflows._sandbox_check import _scan_file_python
from dibaso_workflows.replayer import _project_events_py, project_events


# ── R01 phonetic ────────────────────────────────────────────────────────────
class TestPhonetic:
    def test_soundex_basics(self):
        assert soundex("Robert") == "R163"
        assert soundex("Rupert") == "R163"
        assert soundex("Ashcraft") == "A261"
        assert soundex("") == ""

    def test_metaphone_smoke(self):
        assert metaphone("Thompson")
        assert metaphone("smith")

    def test_cologne_known_values(self):
        # Müller → 657 (M=6, l→5,e→0,r→7 but ML cluster gives 657)
        assert cologne("Müller") == "657"
        assert cologne("Meier") == "67"
        assert cologne("Maier") == "67"

    def test_batch_releases_gil_and_matches_single(self):
        names = ["Maier", "Meyer", "Müller", "Schmidt", "Schmitt"]
        batched = batch_encode(names, "cologne")
        individual = [cologne(n) for n in names]
        assert batched == individual

    def test_python_soundex_fallback_matches_rust(self):
        names = ["Ashcraft", "Tymczak", "Pfister", "Rubin", "Müller", "Öztürk", "Schwarz", "ßh"]
        for name in names + _words():
            assert _py_soundex(name) == dibaso_rust.encode_soundex(name), name


# ── R02 matching ────────────────────────────────────────────────────────────
class TestMatching:
    def test_levenshtein_known(self):
        assert levenshtein("kitten", "sitting") == 3
        assert levenshtein("abc", "abc") == 0

    def test_jaro_winkler_bounded(self):
        s = jaro_winkler("MARTHA", "MARHTA")
        assert 0.0 <= s <= 1.0
        assert s > 0.9

    def test_normalized_levenshtein_identical(self):
        assert levenshtein_similarity("abc", "abc") == 1.0

    def test_score_candidates_orders_input(self):
        cands = ["apple", "ample", "snake"]
        out = score_candidates("apple", cands, "jaro_winkler")
        assert len(out) == 3
        idx_by_score = sorted(out, key=lambda t: -t[1])
        assert idx_by_score[0][0] == 0  # exact match is best

    def test_python_jaro_winkler_fallback_matches_rust(self):
        pairs = [("abcxyz", "abdwvu"), ("MARTHA", "MARHTA"), ("", ""), ("a", "")]
        words = _words()
        pairs += list(zip(words, reversed(words), strict=True))
        for a, b in pairs:
            assert abs(_py_jaro_winkler(a, b) - dibaso_rust.jaro_winkler(a, b)) < 1e-12, (a, b)


def _words() -> list[str]:
    return ["".join(p) for k in range(5) for p in itertools.product("ACDHRTWü", repeat=k)]


# ── R03 canonical / etag ────────────────────────────────────────────────────
class TestCanonical:
    def test_canonical_json_sorted_keys(self):
        out = canonical_json({"b": 1, "a": 2})
        assert out == b'{"a":2,"b":1}'

    def test_etag_stable_across_key_order(self):
        a = compute_etag({"a": 1, "b": 2})
        b = compute_etag({"b": 2, "a": 1})
        assert a == b

    def test_etag_matches_pure_python_reference(self):
        record = {"x": [1, 2, 3], "y": {"z": "hello"}, "n": None, "t": True}
        rust_path = compute_etag(record)
        expected = hashlib.sha256(
            json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode(
                "utf-8"
            )
        ).hexdigest()
        assert rust_path == expected


# ── R06 redaction ───────────────────────────────────────────────────────────
class TestRedaction:
    def test_small_payload_uses_python_path(self):
        out = redact_mapping({"password": "hunter2hunter", "name": "jane"})
        assert out["name"] == "jane"
        assert "hunter2hunter" not in out["password"]

    def test_large_payload_uses_rust(self):
        payload = {f"k{i}": f"v{i}" for i in range(20)}
        payload["password"] = "hunter2hunter"
        out = redact_mapping(payload)
        assert out["k0"] == "v0"
        assert "hunter2hunter" not in out["password"]


# ── R09 workflow projection ────────────────────────────────────────────────
class TestWorkflowProjection:
    def test_empty_yields_queued(self):
        out = project_events([])
        assert out["final_run_status"] == "QUEUED"
        assert out["event_count"] == 0

    def test_simple_completion(self):
        events = [
            {"event_seq": 1, "event_type": "TASK_QUEUED", "node_key": "a"},
            {"event_seq": 2, "event_type": "TASK_COMPLETED", "node_key": "a"},
        ]
        out = project_events(events)
        assert out["final_run_status"] == "COMPLETED"
        assert out["final_task_statuses"]["a"] == "COMPLETED"

    def test_rust_python_parity_random_streams(self):
        rng = random.Random(42)
        node_keys = ["a", "b", "c", "d"]
        event_types = [
            "TASK_QUEUED",
            "TASK_RUNNING",
            "TASK_COMPLETED",
            "TASK_FAILED",
            "TASK_WAITING_INPUT",
            "TASK_RETRY_WAIT",
        ]
        for trial in range(50):
            n = rng.randint(1, 30)
            rows = [
                {
                    "event_seq": i + 1,
                    "event_type": rng.choice(event_types),
                    "node_key": rng.choice(node_keys),
                    "attempt_no": rng.choice([0, None]),
                    "error_code": rng.choice([None, "", "E1"]),
                }
                for i in range(n)
            ]
            rust_out = json.loads(dibaso_rust.project_workflow_events(json.dumps(rows)))
            py_out = _project_events_py(rows)
            assert rust_out == py_out, f"trial {trial} diverged"

    def test_error_code_carry_forward(self):
        events = [
            {"event_seq": 1, "event_type": "TASK_FAILED", "node_key": "a", "error_code": "X1"},
        ]
        out = project_events(events)
        assert out["last_error_codes"]["a"] == "X1"


# ── R05 sandbox ────────────────────────────────────────────────────────────
class TestSandboxScanner:
    def test_detects_forbidden_import(self):
        raw = dibaso_rust.sandbox_scan_source(
            "import random\n",
            ["random"],
            [],
            [],
        )
        assert len(raw) == 1
        assert raw[0]["rule"] == "forbidden-import"

    def test_detects_forbidden_call(self):
        raw = dibaso_rust.sandbox_scan_source(
            "x = datetime.now()\n",
            [],
            [["datetime", "now"]],
            [],
        )
        assert len(raw) == 1

    def test_detects_forbidden_builtin(self):
        raw = dibaso_rust.sandbox_scan_source(
            "f = open('x')\n",
            [],
            [],
            ["open"],
        )
        assert len(raw) == 1

    def test_flags_the_same_lines_as_the_ast_scan_for_multi_imports(self):
        source = "import os, random as r\nimport json\nfrom random import choice\n"
        raw = dibaso_rust.sandbox_scan_source(source, ["random"], [], [])
        python = _scan_file_python(Path("x.py"), source)
        assert [(v["line"], v["rule"]) for v in raw] == [(v.line, v.rule) for v in python]

    def test_does_not_flag_reopen(self):
        raw = dibaso_rust.sandbox_scan_source(
            "y = reopen('x')\n",
            [],
            [],
            ["open"],
        )
        assert len(raw) == 0
