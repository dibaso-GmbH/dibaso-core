"""Enterprise Core mock service — FastAPI app."""

from __future__ import annotations

from dibaso_common.observability import log_call

from contextlib import asynccontextmanager

from fastapi import FastAPI

from dibaso_common.errors import register_exception_handlers
from .context_builder import close_pool
from .routes import router

SERVICE_NAME = "enterprise-core-mock"


@asynccontextmanager
@log_call("lifespan")
async def lifespan(app: FastAPI):
    # Seed data is loaded at module level in seed.py;
    # the asyncpg pool (if any) is created lazily on first request.
    try:
        yield
    finally:
        await close_pool()


app = FastAPI(title="Enterprise Core Mock", lifespan=lifespan)
register_exception_handlers(app)
app.include_router(router)


def main() -> None:
    import uvicorn

    uvicorn.run(
        "enterprise_core_mock.main:app",
        host="0.0.0.0",
        port=8055,
        log_level="info",
    )


if __name__ == "__main__":
    main()
