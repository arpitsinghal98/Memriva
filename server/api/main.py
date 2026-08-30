from fastapi import FastAPI

from core.config import get_app_settings

settings = get_app_settings()

app = FastAPI(
    title=settings.name,
    version=settings.version,
    debug=settings.debug,
)


@app.get("/health/live")
async def liveness() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/health/ready")
async def readiness() -> dict[str, str]:
    return {"status": "ready"}
