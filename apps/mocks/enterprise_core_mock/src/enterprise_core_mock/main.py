"""Enterprise Core mock service — FastAPI app; the DB pool is created lazily and closed on shutdown."""

from contextlib import asynccontextmanager

from dibaso_common.errors import register_exception_handlers
from dibaso_common.observability import log_call
from fastapi import FastAPI

from .context_builder import close_pool
from .routes import router


@asynccontextmanager
@log_call("lifespan")
async def lifespan(app: FastAPI):
    try:
        yield
    finally:
        await close_pool()


app = FastAPI(title="Enterprise Core Mock", lifespan=lifespan)
register_exception_handlers(app)
app.include_router(router)


def main() -> None:
    import uvicorn

    uvicorn.run("enterprise_core_mock.main:app", host="0.0.0.0", port=8055, log_level="info")


if __name__ == "__main__":
    main()
