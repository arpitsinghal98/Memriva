"""Create the Memriva FastAPI application."""

from fastapi import FastAPI

app = FastAPI(title="Memriva API")


@app.get("/health/live")
async def liveness() -> dict[str, str]:
    """Confirm that the API process is running."""
    return {"status": "ok"}
