"""
Export service – builds a CSV payload from reviews.
"""

import csv
import io

from app.services.app_store import get_reviews
from app.services.processor import process_reviews


async def build_reviews_csv(app_id: int, limit: int, country: str) -> tuple[str, list[dict]]:
    """Fetch and process reviews, then serialise them to a CSV string.

    Returns:
        A tuple of (csv_content: str, processed_reviews: list[dict]).
    """
    raw = await get_reviews(app_id, limit=limit, country=country)
    processed = process_reviews(raw)

    if not processed:
        return "", processed

    fieldnames = list(processed[0].keys())
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(processed)
    buffer.seek(0)

    return buffer.getvalue(), processed

