from __future__ import annotations

from fastapi.responses import JSONResponse

# FastAPI >=0.111 serializes via Pydantic natively, making ORJSONResponse
# unnecessary.  Using plain JSONResponse avoids the deprecation warning.
DEFAULT_JSON_RESPONSE_CLASS = JSONResponse

__all__ = ["DEFAULT_JSON_RESPONSE_CLASS"]
