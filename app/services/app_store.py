"""
TASK 1: DATA COLLECTION:
Script which is collecting reviews from app store using iTunes RSS Feed.
"""

import httpx

ITUNES_RSS_URL = (
    "https://itunes.apple.com/{country}/rss/customerreviews/"
    "page={page}/id={app_id}/sortby=mostrecent/json"
)

MAX_PAGES = 10
PAGE_SIZE = 50


async def get_reviews(app_id: int, limit: int = 100, country: str = "ua") -> list[dict]:
    reviews = []

    async with httpx.AsyncClient(timeout=15) as client:
        for page in range(1, MAX_PAGES + 1):
            if len(reviews) >= limit:
                break

            url = ITUNES_RSS_URL.format(country=country, page=page, app_id=app_id)
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                              "(KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36"
            }
            response = await client.get(url, headers=headers)

            response.raise_for_status()

            data = response.json()
            feed = data.get("feed", {})
            entries = feed.get("entry", [])

            print("URL:", url)
            print("STATUS:", response.status_code)
            print("ENTRIES:", len(entries))
            print("FEED KEYS:", feed.keys())

            if entries:
                print("FIRST ENTRY:", entries[0])

            if not entries:
                break

            for entry in entries:
                # Skip app metadata entries (no im:rating field)
                if "im:rating" not in entry:
                    continue
                reviews.append({
                    "id": entry.get("id", {}).get("label"),
                    "author": entry.get("author", {}).get("name", {}).get("label"),
                    "title": entry.get("title", {}).get("label"),
                    "content": entry.get("content", {}).get("label"),
                    "rating": entry.get("im:rating", {}).get("label"),
                    "version": entry.get("im:version", {}).get("label"),
                    "updated": entry.get("updated", {}).get("label"),
                })

    return reviews[:limit]
