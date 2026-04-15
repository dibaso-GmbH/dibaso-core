from __future__ import annotations

import json
from typing import Any


try:  # pragma: no cover - depends on optional runtime dependency
    import orjson  # type: ignore[import-not-found]
except ModuleNotFoundError:  # pragma: no cover - exercised in lightweight test environments
    orjson = None


def dumps(obj: Any) -> bytes:
    """Serialize to JSON bytes.

    Prefer orjson when available, but keep a stdlib fallback so lightweight test
    environments can still import the framework without the full runtime stack.
    """
    if orjson is not None:
        return orjson.dumps(obj, option=orjson.OPT_NON_STR_KEYS | orjson.OPT_NAIVE_UTC)
    return json.dumps(obj, separators=(",", ":"), default=str).encode("utf-8")


def loads(data: bytes | str) -> Any:
    """Deserialize JSON using orjson when available, else stdlib json."""
    if isinstance(data, bytes):
        text = data.decode("utf-8")
    else:
        text = data
    if orjson is not None:
        return orjson.loads(text)
    return json.loads(text)
