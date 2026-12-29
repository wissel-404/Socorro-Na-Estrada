from fastapi import APIRouter

from app.api.v1.domains import companies, platform, requests

api_router = APIRouter()


@api_router.get("/health", tags=["System"])
async def health() -> dict[str, str]:
    """Report API availability."""
    return {"status": "ok"}


api_router.include_router(requests.router)
api_router.include_router(companies.router)
api_router.include_router(platform.router)
