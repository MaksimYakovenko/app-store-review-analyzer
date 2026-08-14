# App Store Review Analyzer

A FastAPI service that fetches iOS App Store reviews via the iTunes RSS Feed, processes them, computes statistics, and runs NLP-based sentiment analysis.

---

## Features

| Layer | What it does |
|---|---|
| **Data collection** | Fetches up to 500 reviews from the iTunes RSS Feed (up to 10 pages × 50 per page) |
| **Processing** | Strips HTML, normalises whitespace, and validates ratings |
| **Metrics** | Total reviews, average rating, per-star distribution |
| **Insights** | Sentiment classification (TextBlob + lexical rules + star rating), top negative keywords, actionable improvement suggestions |
| **Export** | Download all reviews as a CSV file |

---

## Project Structure

```
app-store-review-analyzer/
├── app/
│   ├── main.py               # FastAPI application entry point
│   ├── api/
│   │   └── reviews.py        # Route handlers (thin controllers)
│   └── services/
│       ├── app_store.py      # iTunes RSS Feed client
│       ├── processor.py      # Text cleaning & normalisation
│       ├── metrics.py        # Rating statistics
│       ├── insights.py       # NLP sentiment & keyword analysis
│       └── export.py         # CSV export builder
├── Dockerfile
├── requirements.txt
└── test.py
```

---

## Requirements

- Python **3.10+**
- pip

---

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/app-store-review-analyzer.git
cd app-store-review-analyzer
```

### 2. Create and activate a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Download NLTK data (required for stopwords used in insights)

```bash
python -c "import nltk; nltk.download('stopwords')"
```

### 5. Run the server

```bash
uvicorn app.main:app --reload
```

The API is now available at **http://localhost:8000**.  
Interactive docs: **http://localhost:8000/docs**

---

## Docker Setup

### Build the image

```bash
docker build -t app-store-review-analyzer .
```

### Run the container

```bash
docker run -p 8000:8000 app-store-review-analyzer
```

---

## API Endpoints

All endpoints share the same query parameters:

| Parameter | Type | Default | Description |
|---|---|---|---|
| `limit` | int | `100` | Max number of reviews to fetch (1 – 500) |
| `country` | str | `us` | Two-letter App Store country code (e.g. `us`, `gb`, `ua`) |

### `GET /reviews/{app_id}`

Returns processed reviews (cleaned text + integer rating).

```bash
curl "http://localhost:8000/reviews/544007664?limit=50&country=us"
```

**Response** – array of review objects:
```json
[
  {
    "rating": 5,
    "title": "Great job",
    "content": "YouTube take it to the next level"
  }
]
```

---

### `GET /reviews/{app_id}/metrics`

Returns rating statistics.

```bash
curl "http://localhost:8000/reviews/544007664/metrics?limit=100&country=us"
```

**Response:**
```json
{
  "total_reviews": 50,
  "average_rating": 3.42,
  "rating_distribution": {
    "5": { "percentage": 44.0 },
    "4": { "percentage": 6.0 },
    "3": { "percentage": 2.0 },
    "2": { "percentage": 6.0 },
    "1": { "percentage": 42.0 }
  }
}
```

---

### `GET /reviews/{app_id}/insights`

Returns NLP sentiment analysis, top negative keywords, and actionable suggestions.

```bash
curl "http://localhost:8000/reviews/544007664/insights?limit=100&country=us"
```

**Response:**
```json
{
  "sentiment_breakdown": {
    "positive": { "percentage": 46.0 },
    "neutral":  { "percentage": 8.0 },
    "negative": { "percentage": 46.0 }
  },
  "reviews_with_sentiment": [ ... ],
  "negative_review_keywords": [
    { "keyword": "ads", "count": 18 },
    { "keyword": "crash", "count": 5 }
  ],
  "actionable_insights": [
    "Advertising: Users frequently complain about excessive or intrusive ads. ..."
  ]
}
```

#### How sentiment is calculated

Each review is classified using a weighted combination of three signals:

| Signal | Weight | Notes |
|---|---|---|
| **Star rating** | 55 % | Strongest signal; maps 1–5 stars to −1 … +1 |
| **TextBlob polarity** | 25 % | General English NLP model |
| **Lexical rules** | 20 % | Domain-specific phrases ("too many ads", "keeps crashing") and word lists |

A review is classified as **positive** if the combined score ≥ 0.20, **negative** if ≤ −0.20, and **neutral** otherwise.  
If a strong negative phrase is detected and the star rating is ≤ 3, the score is capped below −0.15 to prevent misclassification.

---

### `GET /reviews/{app_id}/download`

Downloads all fetched reviews as a CSV file.

```bash
curl -OJ "http://localhost:8000/reviews/544007664/download?limit=200&country=us"
```

The file is named `reviews_{app_id}_{country}.csv`.

---

## Finding an App ID

The App Store app ID is the number in the app's URL:

```
https://apps.apple.com/us/app/youtube/id544007664
                                         ^^^^^^^^^
                                         app_id = 544007664
```

---

## Known Limitations

- The iTunes RSS Feed returns **at most 50 reviews per page** and **up to 10 pages** (500 reviews maximum).  
  If fewer reviews than `limit` exist, the actual count will be lower.
- Only the **most recent** reviews are available through the RSS Feed (`sortby=mostrecent`).
- Sentiment analysis is English-language optimised. Reviews in other languages may be less accurate.

---

## Live Demo

Deployed on Railway: [https://app-store-review-analyzer-production.up.railway.app/docs](https://app-store-review-analyzer-production.up.railway.app/docs)
