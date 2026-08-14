"""TASK 4: INSIGHTS GENERATION

NLP-based sentiment analysis, keyword extraction from negative reviews,
and actionable improvement suggestions.
"""

import re
from collections import Counter

from textblob import TextBlob
from nltk.corpus import stopwords


_STOP_WORDS = set(stopwords.words("english"))


# Words that are too generic to be useful as negative-review keywords.
_EXTRA_NOISE = {
    "app",
    "apps",
    "application",
    "youtube",
    "one",
    "ive",
    "im",
    "get",
    "got",
    "would",
    "could",
    "also",
    "really",
    "even",
    "use",
    "used",
    "using",
    "make",
    "made",
    "still",
    "every",
    "like",
    "just",
    "cant",
    "dont",
    "wont",
    "isnt",
    "doesnt",
    "didnt",
    "way",
    "time",
    "back",
    "need",
    "want",
    "good",
    "bad",
    "great",
    "terrible",
    "horrible",
    "lot",
    "much",
    "many",
    "update",
    "updates",
    "version",
    "phone",
    "please",
    "work",
    "works",
    "working",
    "tried",
    "try",
    "keep",
    "keeps",
    "thing",
    "things",
    "really",
    "feel",
    "felt",
    "think",
    "know",
    "said",
    "say",
    "says",
    "people",
    "person",
}


# Domain-specific phrases that TextBlob often handles poorly.
_NEGATIVE_PHRASES = {
    "too many ads",
    "too much ads",
    "so many ads",
    "many ads",
    "ads everywhere",
    "ads every minute",
    "ads every few minutes",
    "incessant ads",
    "excessive ads",
    "intrusive ads",
    "annoying ads",
    "unskippable ads",
    "ads are crazy",
    "ads have become a problem",
    "way too many ads",
    "full of ads",
    "ad riddled",
    "adware",
    "worst app",
    "worst update",
    "starting to hate",
    "hate this app",
    "doesn't work",
    "doesnt work",
    "not working",
    "isn't working",
    "isnt working",
    "keeps crashing",
    "randomly crashes",
    "very frustrating",
    "extremely annoying",
    "not user friendly",
    "terrible ui",
    "bad ui",
    "broken feature",
    "feature is broken",
}


_POSITIVE_PHRASES = {
    "love it",
    "love youtube",
    "i love",
    "really good",
    "very good",
    "so good",
    "great app",
    "amazing app",
    "youtube is amazing",
    "youtube is great",
    "works perfectly",
    "excellent",
    "the best",
    "highly recommend",
}


# Explicit sentiment words.
_NEGATIVE_WORDS = {
    "hate",
    "horrible",
    "terrible",
    "worst",
    "awful",
    "annoying",
    "frustrating",
    "frustrated",
    "ridiculous",
    "useless",
    "broken",
    "crash",
    "crashes",
    "crashing",
    "bug",
    "bugs",
    "lag",
    "laggy",
    "slow",
    "problem",
    "problems",
    "issue",
    "issues",
    "fail",
    "fails",
    "failed",
    "failure",
    "remove",
    "removed",
    "disappointed",
    "disappointing",
    "invasive",
    "intrusive",
    "oppressive",
    "dreadful",
    "crazy",
}


_POSITIVE_WORDS = {
    "love",
    "amazing",
    "excellent",
    "awesome",
    "great",
    "perfect",
    "perfectly",
    "good",
    "enjoy",
    "enjoyable",
    "helpful",
    "useful",
    "fantastic",
    "best",
    "wonderful",
    "satisfying",
}


# Product-specific problem themes.
_THEME_RULES: list[tuple[set[str], str]] = [
    (
        {
            "ad",
            "ads",
            "advertising",
            "advertisement",
            "advertisements",
            "commercial",
            "commercials",
        },
        (
            "Advertising: Users frequently complain about excessive or "
            "intrusive ads. Review ad frequency, placement, repetition, "
            "and interruption of video playback."
        ),
    ),
    (
        {
            "crash",
            "crashes",
            "crashing",
            "freeze",
            "freezes",
            "frozen",
            "bug",
            "bugs",
            "error",
            "errors",
            "broken",
        },
        (
            "Stability: Users report crashes, bugs, or broken functionality. "
            "Prioritise regression testing and stability fixes."
        ),
    ),
    (
        {
            "lag",
            "laggy",
            "slow",
            "loading",
            "performance",
            "speed",
        },
        (
            "Performance: Users report slow or laggy behaviour. "
            "Profile playback, loading, and other performance-critical paths."
        ),
    ),
    (
        {
            "ui",
            "interface",
            "design",
            "layout",
            "navigation",
            "navigate",
            "fullscreen",
            "screen",
            "button",
        },
        (
            "UI/UX: Users report problems with navigation, layout, "
            "buttons, or recent interface changes. Review recent UX changes "
            "and validate them with usability testing."
        ),
    ),
    (
        {
            "comments",
            "comment",
            "replies",
            "reply",
        },
        (
            "Comments: Users report problems viewing comments or replies. "
            "Investigate comment loading and reply rendering."
        ),
    ),
    (
        {
            "algorithm",
            "recommended",
            "recommendation",
            "recommendations",
            "feed",
            "homepage",
        },
        (
            "Recommendations: Users report problems with recommendations "
            "and homepage content. Review ranking and personalization logic."
        ),
    ),
    (
        {
            "content",
            "videos",
            "video",
            "ai",
            "inappropriate",
            "violent",
            "fake",
            "news",
            "moderation",
            "censorship",
        },
        (
            "Content & Moderation: Users raise concerns about inappropriate "
            "content, AI-generated content, moderation, or content quality. "
            "Review moderation and content-ranking policies."
        ),
    ),
    (
        {
            "cast",
            "casting",
            "tv",
            "chromecast",
        },
        (
            "Casting: Users report difficulties connecting to TVs or using "
            "casting controls. Review the casting flow and recent UI changes."
        ),
    ),
    (
        {
            "playlist",
            "playlists",
            "music",
            "song",
            "songs",
            "audio",
        },
        (
            "Playback & Music: Users report problems with playlists, "
            "automatic playback, or music behaviour. Review playback state "
            "and queue management."
        ),
    ),
]


def _normalize_text(text: str) -> str:
    """Normalize text for phrase matching."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s']", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _rating_polarity(rating: int | float | None) -> float:
    """Convert a 1-5 star rating to a -1..1 sentiment score."""
    if rating is None:
        return 0.0

    if rating <= 1:
        return -1.0

    if rating == 2:
        return -0.6

    if rating == 3:
        return 0.0

    if rating == 4:
        return 0.6

    return 1.0


def _lexical_polarity(text: str) -> float:
    """
    Calculate a lightweight domain-aware lexical sentiment score.

    This supplements TextBlob for short phrases such as:
    'too many ads', 'worst update', 'love it', etc.
    """
    normalized = _normalize_text(text)
    words = normalized.split()

    score = 0.0

    for phrase in _NEGATIVE_PHRASES:
        if phrase in normalized:
            score -= 0.8

    for phrase in _POSITIVE_PHRASES:
        if phrase in normalized:
            score += 0.8

    for word in words:
        if word in _NEGATIVE_WORDS:
            score -= 0.15

        if word in _POSITIVE_WORDS:
            score += 0.15

    return max(-1.0, min(1.0, score))


def _calculate_sentiment(
    text: str,
    rating: int | float | None,
) -> tuple[str, float]:
    """
    Calculate sentiment using rating + TextBlob + domain-specific signals.

    Rating is intentionally weighted strongly because App Store reviews
    provide an explicit user sentiment signal.
    """
    blob = TextBlob(text)
    text_polarity = blob.sentiment.polarity

    rating_score = _rating_polarity(rating)
    lexical_score = _lexical_polarity(text)

    # Rating is the strongest signal.
    combined_score = (
        rating_score * 0.55
        + text_polarity * 0.25
        + lexical_score * 0.20
    )

    # Explicit negative lexical evidence should prevent obvious
    # negative reviews from becoming positive.
    normalized = _normalize_text(text)

    has_strong_negative_phrase = any(
        phrase in normalized
        for phrase in _NEGATIVE_PHRASES
    )

    if has_strong_negative_phrase and rating is not None and rating <= 3:
        combined_score = min(combined_score, -0.15)

    if combined_score >= 0.20:
        label = "positive"
    elif combined_score <= -0.20:
        label = "negative"
    else:
        label = "neutral"

    return label, round(combined_score, 3)


def _tokenize(text: str) -> list[str]:
    """Tokenize and keep meaningful domain/problem words."""
    normalized = _normalize_text(text)

    tokens = normalized.split()

    return [
        token
        for token in tokens
        if (
            token.isalpha()
            and token not in _STOP_WORDS
            and token not in _EXTRA_NOISE
            and len(token) > 2
        )
    ]


def _extract_keywords(negative_reviews: list[dict]) -> list[dict]:
    """
    Extract useful keywords from negative reviews.

    Counts only meaningful words and adds important multi-word phrases.
    """
    word_counter: Counter[str] = Counter()
    phrase_counter: Counter[str] = Counter()

    important_phrases = {
        "too many ads",
        "unskippable ads",
        "intrusive ads",
        "ad every minute",
        "app crashes",
        "keeps crashing",
        "not working",
        "doesnt work",
        "doesn't work",
        "broken replies",
        "broken comments",
        "terrible ui",
        "bad update",
        "worst update",
        "recommendation algorithm",
        "too much ai",
        "ai slop",
    }

    for review in negative_reviews:
        text = (
            f"{review.get('title', '')} "
            f"{review.get('content', '')}"
        )

        normalized = _normalize_text(text)

        word_counter.update(_tokenize(text))

        for phrase in important_phrases:
            if phrase in normalized:
                phrase_counter[phrase] += 1

    results = []

    # Add important phrases first.
    for phrase, count in phrase_counter.most_common():
        results.append(
            {
                "keyword": phrase,
                "count": count,
            }
        )

    # Then add individual keywords.
    for word, count in word_counter.most_common():
        results.append(
            {
                "keyword": word,
                "count": count,
            }
        )

    return results[:20]


def _generate_actionable_insights(
    negative_reviews: list[dict],
) -> list[str]:
    """Generate insights from all negative review content."""
    all_negative_text = " ".join(
        (
            f"{review.get('title', '')} "
            f"{review.get('content', '')}"
        )
        for review in negative_reviews
    )

    tokens = set(_tokenize(all_negative_text))

    normalized = _normalize_text(all_negative_text)

    # Add phrase-derived concepts.
    if "too many ads" in normalized:
        tokens.add("ads")

    if "unskippable ads" in normalized:
        tokens.add("ads")

    if "inappropriate" in normalized:
        tokens.add("content")

    if "ai slop" in normalized:
        tokens.add("ai")

    insights = []

    for trigger_words, insight_text in _THEME_RULES:
        if trigger_words & tokens:
            insights.append(insight_text)

    return insights


def analyze_insights(processed_reviews: list[dict]) -> dict:
    """Run NLP analysis on processed App Store reviews."""
    if not processed_reviews:
        return {
            "sentiment_breakdown": {
                "positive": {"percentage": 0},
                "neutral": {"percentage": 0},
                "negative": {"percentage": 0},
            },
            "reviews_with_sentiment": [],
            "negative_review_keywords": [],
            "actionable_insights": [],
        }

    reviews_with_sentiment = []
    sentiment_counts: Counter[str] = Counter()
    negative_reviews = []

    for review in processed_reviews:
        title = review.get("title", "")
        content = review.get("content", "")

        text = f"{title} {content}".strip()

        rating = review.get("rating")

        label, score = _calculate_sentiment(
            text=text,
            rating=rating,
        )

        sentiment_counts[label] += 1

        enriched_review = {
            **review,
            "sentiment": label,
            "sentiment_score": score,
        }

        reviews_with_sentiment.append(enriched_review)

        if label == "negative":
            negative_reviews.append(enriched_review)

    total = len(processed_reviews)

    sentiment_breakdown = {
        label: {
            "percentage": round(
                sentiment_counts[label] / total * 100,
                1,
            ),
        }
        for label in ("positive", "neutral", "negative")
    }

    negative_review_keywords = _extract_keywords(
        negative_reviews
    )

    actionable_insights = _generate_actionable_insights(
        negative_reviews
    )

    return {
        "sentiment_breakdown": sentiment_breakdown,
        "reviews_with_sentiment": reviews_with_sentiment,
        "negative_review_keywords": negative_review_keywords,
        "actionable_insights": actionable_insights,
    }
