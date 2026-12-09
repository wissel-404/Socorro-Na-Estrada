from fastapi import APIRouter

router = APIRouter()


@router.get("/health", tags=["System"])
async def health() -> dict[str, str]:
    """Report API availability."""
    return {"status": "ok"}
