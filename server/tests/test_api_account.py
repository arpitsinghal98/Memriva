"""Verify the authenticated account API contract."""

from uuid import uuid7

from fastapi.testclient import TestClient

from api.auth import get_current_user
from api.main import app
from models import User, UserStatus

client = TestClient(app)


def test_account_requires_authentication() -> None:
    """Reject an account request without a Firebase bearer token."""
    response = client.get("/api/v1/account")

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_account_returns_safe_current_user_fields() -> None:
    """Return only the public account representation for the verified caller."""
    user_id = uuid7()
    current_user = User(
        id=user_id,
        email="person@example.com",
        email_verified=True,
        display_name="Memriva User",
        avatar_url="https://example.com/avatar.png",
        status=UserStatus.ACTIVE,
    )

    def override_current_user() -> User:
        """Return a stable authenticated user without Firebase or Neon access."""
        return current_user

    app.dependency_overrides[get_current_user] = override_current_user
    try:
        response = client.get("/api/v1/account")
    finally:
        app.dependency_overrides.pop(get_current_user)

    assert response.status_code == 200
    assert response.json() == {
        "id": str(user_id),
        "email": "person@example.com",
        "email_verified": True,
        "display_name": "Memriva User",
        "avatar_url": "https://example.com/avatar.png",
        "status": "active",
    }
