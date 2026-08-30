"""Verify the API's liveness and readiness contracts."""

from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_liveness() -> None:
    """Confirm the liveness endpoint reports a running API process."""
    response = client.get("/health/live")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readiness() -> None:
    """Confirm the readiness endpoint reports completed API initialization."""
    response = client.get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}
