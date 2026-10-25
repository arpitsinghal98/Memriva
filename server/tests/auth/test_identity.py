"""Test the trusted authenticated identity contract."""

import pytest
from pydantic import HttpUrl, ValidationError

from auth.identity import AuthenticatedIdentity


def test_authenticated_identity_accepts_verified_google_profile() -> None:
    """Preserve trusted Google claims in an immutable typed model."""
    identity = AuthenticatedIdentity(
        firebase_uid="firebase-user-1",
        email="user@example.com",
        email_verified=True,
        display_name="Memriva User",
        avatar_url=HttpUrl("https://example.com/avatar.png"),
    )

    assert identity.firebase_uid == "firebase-user-1"
    assert identity.email == "user@example.com"
    assert identity.email_verified is True
    assert identity.display_name == "Memriva User"
    assert str(identity.avatar_url) == "https://example.com/avatar.png"


def test_authenticated_identity_rejects_untrusted_extra_values() -> None:
    """Reject identity data outside the explicit trusted contract."""
    with pytest.raises(ValidationError):
        AuthenticatedIdentity.model_validate(
            {
                "firebase_uid": "firebase-user-1",
                "email": "user@example.com",
                "email_verified": True,
                "role": "admin",
            }
        )
