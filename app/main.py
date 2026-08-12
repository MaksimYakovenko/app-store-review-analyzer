from fastapi import FastAPI

from app.api.reviews import router as reviews_router


app = FastAPI(
    title="App Store Review Analyzer",
    version="1.0.0",
)

app.include_router(reviews_router)


@app.get("/health")
async def health():
    return {"status": "ok"}