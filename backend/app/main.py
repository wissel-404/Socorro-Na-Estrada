from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.errors import register_error_handling
from app.core.logging import configure_logging
from app.core.scheduler import running_jobs

configure_logging()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    async with running_jobs():
        yield

app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)

register_error_handling(app)

# Added last, so it is the outermost: errors also get the CORS headers.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/", tags=["System"])
async def root() -> dict[str, str]:
    """Return basic API information."""
    return {
        "name": settings.app_name,
        "description": "Na estrada, nunca estás sozinho.",
        "status": "development",
    }


@app.get("/health", tags=["System"])
async def health() -> dict[str, str]:
    """Report API availability."""
    return {"status": "ok"}
