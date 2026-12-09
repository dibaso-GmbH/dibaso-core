"""Every literal ``AppError("CODE", meta={...})`` in dibaso_workflows fills every placeholder of its en/de template."""

import ast
from pathlib import Path
from string import Formatter

import pytest
from dibaso_common.error_messages import resolve_message

SRC = Path(__file__).resolve().parents[2] / "libs/dibaso_workflows/src"


def _literal_calls() -> list:
    calls = []
    for path in sorted(SRC.rglob("*.py")):
        for node in ast.walk(ast.parse(path.read_text("utf-8"))):
            if not (
                isinstance(node, ast.Call)
                and getattr(node.func, "id", None) == "AppError"
                and node.args
                and isinstance(node.args[0], ast.Constant)
            ):
                continue
            meta = next((k.value for k in node.keywords if k.arg == "meta"), ast.Dict([], []))
            keys = {getattr(k, "value", None) for k in getattr(meta, "keys", [None])}
            if None not in keys:
                where = f"{path.relative_to(SRC)}:{node.lineno}"
                calls.append(pytest.param(node.args[0].value, keys, id=where))
    return calls


@pytest.mark.parametrize("locale", ["en", "de"])
@pytest.mark.parametrize(("code", "keys"), _literal_calls())
def test_meta_fills_template(code: str, keys: set[str], locale: str) -> None:
    placeholders = {f for _, f, _, _ in Formatter().parse(resolve_message(code, locale)) if f}
    assert placeholders <= keys, f"{code} misses {placeholders - keys}"
