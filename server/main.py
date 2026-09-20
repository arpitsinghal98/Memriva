"""Create the Memriva FastAPI application."""

from fastapi import FastAPI

from api.v1 import router as api_v1_router

app = FastAPI(title="Memriva API")
app.include_router(api_v1_router, prefix="/api/v1")


@app.get("/health/live", operation_id="getLiveness")
async def liveness() -> dict[str, str]:
    """Confirm that the API process is running."""
    return {"status": "ok"}
