from fastapi import APIRouter, HTTPException

from app.services.app_store import get_reviews
from app.services.processor import process_reviews


router = APIRouter(
    prefix="/reviews",
    tags=["Reviews"],
)


@router.get("/{app_id}")
async def reviews(app_id: int, limit: int = 100, country: str = "us"):
    try:
        raw = await get_reviews(app_id, limit=limit, country=country)
        return process_reviews(raw)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))
