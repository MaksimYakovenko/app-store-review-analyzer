"""
TASK 3: METRICS CALCULATION
Calculate basic statistics from processed reviews.
"""

from collections import Counter


def calculate_metrics(processed_reviews: list[dict]) -> dict:
    if not processed_reviews:
        return {
            "total_reviews": 0,
            "average_rating": None,
            "rating_distribution": {},
        }

    ratings = [r["rating"] for r in processed_reviews]
    total = len(ratings)

    average_rating = round(sum(ratings) / total, 2)

    counts = Counter(ratings)
    rating_distribution = {
        star: {
            "percentage": round(counts.get(star, 0) / total * 100, 1),
        }
        for star in range(5, 0, -1)
    }

    return {
        "total_reviews": total,
        "average_rating": average_rating,
        "rating_distribution": rating_distribution,
    }

