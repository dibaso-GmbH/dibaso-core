"""Default FastAPI response class; FastAPI >= 0.111 serialises via Pydantic, so ORJSONResponse is not needed."""

from fastapi.responses import JSONResponse

DEFAULT_JSON_RESPONSE_CLASS = JSONResponse
