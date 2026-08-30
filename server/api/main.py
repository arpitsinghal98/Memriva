"""Create the FastAPI application and expose operational health endpoints."""

from fastapi import FastAPI

from api.routes.v1.account import router as account_router
from core.config import get_app_settings

settings = get_app_settings()

app = FastAPI(
    title=settings.name,
    version=settings.version,
    debug=settings.debug,
)

app.include_router(account_router, prefix="/api/v1")


@app.get("/health/live")
async def liveness() -> dict[str, str]:
    """Report whether the API process is alive.

    Container orchestrators can call this endpoint to determine whether the
    process can accept HTTP requests. It intentionally avoids external service
    checks so a temporary database outage does not restart a healthy process.

    Returns:
        A stable status payload indicating that the process is running.
    """
    return {"status": "ok"}


@app.get("/health/ready")
async def readiness() -> dict[str, str]:
    """Report whether the API has completed application initialization.

    This endpoint currently confirms only that FastAPI initialized correctly.
    Database and other dependency probes can be added when those services become
    mandatory for serving requests.

    Returns:
        A stable status payload indicating that the API is ready.
    """
    return {"status": "ready"}
