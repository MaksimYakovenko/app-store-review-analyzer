from fastapi import FastAPI

from app.api.reviews import router as reviews_router


app = FastAPI(
    title="App Store Review Analyzer",
    description="A FastAPI application to fetch, process, and analyze app reviews from the App Store.",
)

app.include_router(reviews_router)