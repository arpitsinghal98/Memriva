"""Test the public API health endpoint."""

from fastapi.testclient import TestClient

from main import app


def test_health_endpoint_reports_running_api() -> None:
    """Return a typed success response without authentication."""
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
