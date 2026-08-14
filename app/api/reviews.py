import csv
import io

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse

from app.services.app_store import get_reviews
from app.services.processor import process_reviews
from app.services.metrics import calculate_metrics
from app.services.insights import analyze_insights

router = APIRouter(
    prefix="/reviews",
    tags=["Reviews"],
)


@router.get("/{app_id}")
async def reviews(
        app_id: int,
        limit: int = Query(default=100, gt=0, le=500),
        country: str = Query(default="us", min_length=2, max_length=2)
):
    try:
        raw = await get_reviews(app_id, limit=limit, country=country)
        return process_reviews(raw)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))


@router.get("/{app_id}/metrics")
async def metrics(
        app_id: int,
        limit: int = Query(default=100, gt=0, le=500),
        country: str = Query(default="us", min_length=2, max_length=2)
):
    try:
        raw = await get_reviews(app_id, limit=limit, country=country)
        processed = process_reviews(raw)
        return calculate_metrics(processed)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))


@router.get("/{app_id}/insights")
async def insights(
        app_id: int,
        limit: int = Query(default=100, gt=0, le=500),
        country: str = Query(default="us", min_length=2, max_length=2)
):
    try:
        raw = await get_reviews(app_id, limit=limit, country=country)
        processed = process_reviews(raw)
        return analyze_insights(processed)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))


@router.get(
    "/{app_id}/download",
    response_class=StreamingResponse,
    summary="Download raw reviews as CSV",
)
async def download(
        app_id: int,
        limit: int = Query(default=100, gt=0, le=500),
        country: str = Query(default="us", min_length=2, max_length=2),
):
    """Return all collected reviews as a downloadable CSV file."""
    try:
        raw = await get_reviews(app_id, limit=limit, country=country)
        processed = process_reviews(raw)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))

    if not processed:
        raise HTTPException(status_code=404, detail="No reviews found.")

    fieldnames = list(processed[0].keys())
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(processed)
    buffer.seek(0)

    filename = f"reviews_{app_id}_{country}.csv"
    return StreamingResponse(
        iter([buffer.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


