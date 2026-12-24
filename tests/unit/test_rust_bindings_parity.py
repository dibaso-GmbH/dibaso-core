"""Parity of the Rust bindings with their Python versions; the file is skipped when dibaso_rust is not installed."""

import dataclasses
import hashlib
import itertools
import json
import logging
import random
import uuid
from collections import deque
from datetime import UTC, datetime
from decimal import Decimal
from enum import Enum
from pathlib import Path

import pytest
from dibaso_common import phonetic
from dibaso_common.errors import AppError, app_error_handler
from dibaso_common.matching import (
    _py_jaro_winkler,
    jaro_winkler,
    levenshtein,
    levenshtein_similarity,
    score_candidates,
)
from dibaso_common.observability import logging as log_module
from dibaso_common.observability import redaction
from dibaso_common.observability.logging import DibasoJsonFormatter, format_json_log_record
from dibaso_common.observability.redaction import SENSITIVE_KEYS, redact_mapping, redact_value
from dibaso_common.phonetic import (
    _py_metaphone,
    _py_soundex,
    batch_encode,
    cologne,
    metaphone,
    soundex,
)
from dibaso_examples.rust_hooks import PythonFallbackNormalizer, RustBackedNormalizer
from dibaso_party.text import cologne_phonetic
from dibaso_ui_runtime.etag import canonical_json, compute_etag
from dibaso_workflows._sandbox_check import _scan_file_python
from dibaso_workflows.replayer import _project_events_py, project_events
from starlette.requests import Request

dibaso_rust = pytest.importorskip("dibaso_rust")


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

    def test_python_fallbacks_match_rust(self):
        names = ["Ashcraft", "Tymczak", "Pfister", "Rubin", "Müller", "Öztürk", "Schwarz", "ßh"]
        for name in names + _words() + _fuzz_strings("ABCDEGHIKLMNOPQRSTUVWXYZäöüßé -.", 3000):
            assert _py_soundex(name) == dibaso_rust.encode_soundex(name), name
            assert _py_metaphone(name) == dibaso_rust.encode_metaphone(name), name
            assert cologne_phonetic(name) == dibaso_rust.encode_cologne(name), name

    @pytest.mark.parametrize("encode", [_py_metaphone, dibaso_rust.encode_metaphone])
    def test_metaphone_turns_a_leading_x_into_s(self, encode):
        assert [encode(n) for n in ["Xaver", "Xavier", "X"]] == ["SFR", "SFR", "S"]

    @pytest.mark.parametrize("rust", [True, False])
    def test_none_encodes_as_empty_on_both_paths(self, monkeypatch, rust):
        monkeypatch.setattr(phonetic, "_RUST", rust)
        assert (soundex(None), metaphone(None)) == ("", "")

    @pytest.mark.parametrize("encode", [cologne_phonetic, dibaso_rust.encode_cologne])
    def test_cologne_rejects_none_on_both_paths(self, encode):
        with pytest.raises(TypeError):
            encode(None)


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


def _rng() -> random.Random:
    return random.Random(193)


def _fuzz_strings(alphabet: str, count: int) -> list[str]:
    rng = _rng()
    return ["".join(rng.choices(alphabet, k=rng.randint(0, 12))) for _ in range(count)]


# ── master-data contact normalisation ──────────────────────────────────────
class TestContactNormalization:
    BACKENDS = [PythonFallbackNormalizer(), RustBackedNormalizer()]

    @staticmethod
    def _normalize(backend, first_name, last_name, **address):
        return backend.normalize(
            **{"country_code": "DE", "street_line": "", "postal_code": "", "city": ""} | address,
            first_name=first_name,
            last_name=last_name,
        )

    @pytest.mark.parametrize("backend", BACKENDS)
    @pytest.mark.parametrize(
        ("first", "last", "title", "given", "surname"),
        [
            ("Prof. Dr. Anna", "Weber", "PROF DR", "ANNA", "WEBER"),
            ("Dipl.-Ing. Dr. med. Max", "Muster", "DIPL ING DR MED", "MAX", "MUSTER"),
            ("Hans", "Mueller-Luedenscheid", "", "HANS", "MUELLER LUEDENSCHEID"),
            ("Ursula", "von der Leyen", "", "URSULA", "VON DER LEYEN"),
            ("", "Prof. Dr. Anna Weber", "PROF DR", "", "ANNA WEBER"),
            ("Dr. M.", "Weber", "DR", "M", "WEBER"),
            ("M.", "Dupont", "", "M", "DUPONT"),
            ("Madonna", "", "", "", "MADONNA"),
            ("", "", "", "", ""),
        ],
    )
    def test_splits_titles_given_names_and_surname(
        self, backend, first, last, title, given, surname
    ):
        norm = self._normalize(backend, first, last)
        assert (norm.title, norm.given_names_norm, norm.surname_norm) == (title, given, surname)

    def test_python_fallback_matches_rust(self):
        rng = _rng()
        parts = ["", "Prof.", "Dr.", "med.", "Dipl.-Ing.", "Frau", "Anna", "H.", "Hans-Peter"]
        parts += ["Müller-Lüdenscheid", "von", "der", "Xaver", "Weiß", "Cosic", "  "]
        parts += _fuzz_strings("abcxyzäöüßé -.'", 50)
        aliases = {"genf:ch": "Genève", "BERN:CH": "bern"}
        for _ in range(3000):
            first, last = (" ".join(rng.choices(parts, k=rng.randint(0, 3))) for _ in range(2))
            address = {
                "country_code": rng.choice(["ch", " CH ", "", "de."]),
                "city": rng.choice(["Genf", "bern", "", "Zürich"]),
                "street_line": rng.choice(parts),
                "postal_code": rng.choice(["", "1204", "D-10115"]),
                "place_aliases": rng.choice([None, {}, aliases]),
            }
            python, rust = (self._normalize(b, first, last, **address) for b in self.BACKENDS)
            assert dataclasses.replace(rust, backend=python.backend) == python, (first, last)

    @pytest.mark.parametrize("backend", BACKENDS)
    def test_none_name_is_rejected_by_both_backends(self, backend):
        with pytest.raises(TypeError):
            self._normalize(backend, None, "Weber")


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

    def test_rust_etag_keeps_python_number_text(self):
        record = {"f": 1e-07, "g": 1e20, "big": 2**64, "x": 0.1, "z": -0.0}
        assert (
            dibaso_rust.etag_sha256(json.dumps(record))
            == hashlib.sha256(canonical_json(record)).hexdigest()
        )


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

    def test_python_and_rust_redact_scalars_alike(self):
        rng = _rng()
        scalars = [None, "", "x", "hunter2hunter", "ü€", True, False, 0, -7, 12345678, 2**64]
        scalars += [1.5, 1e-07, 1e20, -0.0, 0.1]
        keys = ["password", "Token", "IBAN", "name", "note"]
        for _ in range(2000):
            payload = {k: rng.choice(scalars) for k in rng.sample(keys, rng.randint(1, 5))}
            payload["nested"] = [dict(payload), rng.choice(scalars)]
            mode, preview = rng.choice(["mask", "drop"]), rng.randint(0, 5)
            rust = dibaso_rust.redact_json(
                json.dumps(payload, ensure_ascii=False), sorted(SENSITIVE_KEYS), mode, preview
            )
            assert json.loads(rust) == redact_value(
                None, payload, mode=mode, preview_chars=preview
            ), payload

    @pytest.fixture
    def not_json(self):
        creds = dataclasses.make_dataclass("Creds", ["password"])
        key = Enum("Key", {"PASSWORD": "password"}, type=str)
        return {f"k{i}": i for i in range(8)} | {
            "id": uuid.UUID(int=1),
            "at": datetime(2026, 12, 24, tzinfo=UTC),
            "amount": Decimal("1.10"),
            "queue": deque([{"password": "hunter2hunter"}]),
            "creds": creds("hunter2hunter"),
            key.PASSWORD: "hunter2hunter",
        }

    def test_log_path_writes_values_that_are_not_json_alike_on_both_paths(
        self, not_json, monkeypatch
    ):
        record = logging.LogRecord("t", logging.INFO, __file__, 1, "m", args=(), exc_info=None)
        record.payload = not_json
        formatter = DibasoJsonFormatter(service_name="svc")
        with_rust = formatter.format(record).split(',"level"', 1)[1]
        monkeypatch.setattr(redaction, "_RUST", False)
        monkeypatch.setattr(log_module, "_RUST", False)
        assert formatter.format(record).split(',"level"', 1)[1] == with_rust
        assert '"id":"00000000-0000-0000-0000-000000000001"' in with_rust
        assert "hunter2hunter" not in with_rust

    async def test_error_path_writes_values_that_are_not_json_alike_on_both_paths(
        self, not_json, monkeypatch
    ):
        request = Request({"type": "http", "headers": []})
        error = AppError("EINVOICE_UNSAFE_XML", meta=not_json)
        with_rust = (await app_error_handler(request, error)).body
        monkeypatch.setattr(redaction, "_RUST", False)
        assert (await app_error_handler(request, error)).body == with_rust
        assert b"hunter2hunter" not in with_rust


class TestLogFormatter:
    FIELDS = dict(
        timestamp="t",
        level="INFO",
        logger_name="l",
        event="e",
        message='m\x01\n"\u2028\x7f\u00fc',
        service="s",
        version="v",
        environment="env",
    )

    @pytest.mark.parametrize(
        "extra",
        [
            {"duration_ms": 12},
            {"duration_ms": float("inf")},
            {"status_code": True},
            {"payload": "{bad"},
            {"payload": '{"x": NaN}'},
            {
                "payload": json.dumps(
                    {"b": 1e-07, "a": 2**70, "c": [1.0, "\u00fc"]}, ensure_ascii=False
                )
            },
            {"exc_info": "Traceback\n  line"},
            {
                "request_id": "r",
                "trace_id": "t",
                "route": "/x",
                "method": "GET",
                "status_code": 200,
            },
        ],
    )
    def test_python_and_rust_write_the_same_text(self, extra):
        rust = dibaso_rust.format_json_log_record(**self.FIELDS, **extra)
        assert format_json_log_record(**self.FIELDS, **extra) == rust

    @pytest.mark.parametrize("status_code", [-1, 70000])
    def test_rust_refuses_the_status_codes_that_python_refuses(self, status_code):
        with pytest.raises(OverflowError):
            dibaso_rust.format_json_log_record(**self.FIELDS, status_code=status_code)

    def test_python_and_rust_write_random_durations_alike(self):
        rng = _rng()
        values = [rng.uniform(-1e3, 1e3) * 10.0 ** rng.randint(-12, 25) for _ in range(5000)]
        values += [0.0, -0.0, 5e-324, 1e-5, 1e-6, 9.999999999999999e-6, 1e16, 9999999999999998.0]
        for value in values:
            rust = dibaso_rust.format_json_log_record(**self.FIELDS, duration_ms=value)
            assert format_json_log_record(**self.FIELDS, duration_ms=value) == rust, value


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
        rng = _rng()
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
