"""
TASK 2: DATA PROCESSING
Extract and clean the relevant information from the raw reviews.
"""

import re


def _clean_text(text: str) -> str:
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"[^\w\s\-.,!?'\"()]", "", text, flags=re.UNICODE)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def process_reviews(raw_reviews: list[dict]) -> list[dict]:
    processed = []

    for review in raw_reviews:
        title = _clean_text(review.get("title") or "")
        content = _clean_text(review.get("content") or "")

        try:
            rating = int(review.get("rating") or 0)
        except (ValueError, TypeError):
            rating = 0

        text = " ".join(filter(None, [title.lower(), content.lower()]))

        processed.append({
            "rating": rating,
            "title": title,
            "content": content,
            "text": text,
        })

    return processed

