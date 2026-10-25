"""Create and configure the Memriva HTTP API."""

from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict


class HealthResponse(BaseModel):
    """Describe the response returned by the health endpoint."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    status: Literal["ok"]


app = FastAPI(title="Memriva API")


@app.get("/health", response_model=HealthResponse, tags=["system"])
async def health() -> HealthResponse:
    """Confirm that the API process is accepting requests."""
    return HealthResponse(status="ok")
