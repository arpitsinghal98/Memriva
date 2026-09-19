"""Test the API health endpoints."""

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_liveness() -> None:
    """Confirm that the API reports itself as alive."""
    response = client.get("/health/live")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
