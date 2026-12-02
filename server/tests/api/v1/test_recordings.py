"""Test recording creation through the API with a mocked database session."""

from datetime import UTC, datetime
from typing import cast
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid7

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import AsyncSession

import api.v1.recordings as recordings_api
import auth.dependencies as auth_dependencies
from auth import AuthenticatedIdentity, InvalidAuthenticationTokenError
from database import get_database_session
from main import app
from models import Recording, RecordingStatus, User

_START_REQUEST = {"timezone": "America/Los_Angeles"}
_BEARER_HEADERS = {"Authorization": "Bearer valid-firebase-token"}


@pytest.fixture
def session_mock(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    """Stub Firebase verification and the request-scoped database session."""
    identity = AuthenticatedIdentity(
        firebase_uid="firebase-user-1",
        email="user@example.com",
        email_verified=True,
    )

    def verify_token(token: str) -> AuthenticatedIdentity:
        assert token == "valid-firebase-token"
        return identity

    user = User(firebase_uid=identity.firebase_uid, email=identity.email)
    user.id = uuid7()
    session = MagicMock(spec=AsyncSession)
    session.scalar.return_value = user
    monkeypatch.setattr(auth_dependencies, "verify_google_id_token", verify_token)
    monkeypatch.setitem(
        app.dependency_overrides,
        get_database_session,
        lambda: cast(AsyncSession, session),
    )
    return session


@pytest.mark.parametrize("title", [None, "Morning notes"])
def test_start_recording_creates_session_for_verified_user(
    session_mock: MagicMock, monkeypatch: pytest.MonkeyPatch, title: str | None
) -> None:
    """Persist the resolved owner's ID and a server-generated UTC start time."""
    started_at = datetime(2026, 12, 2, 17, tzinfo=UTC)
    clock = MagicMock(spec=datetime)
    clock.now.return_value = started_at
    monkeypatch.setattr(recordings_api, "datetime", clock)
    owner = cast(User, session_mock.scalar.return_value)

    async def lookup_owner(_statement: object) -> User:
        clock.now.assert_called_once_with(UTC)
        return owner

    session_mock.scalar.side_effect = lookup_owner
    recording_id = uuid7()

    async def flush() -> None:
        recording = cast(Recording, session_mock.add.call_args.args[0])
        recording.id = recording_id

    session_mock.flush.side_effect = flush
    payload: dict[str, str] = dict(_START_REQUEST)
    if title is not None:
        payload["title"] = title
    with TestClient(app) as client:
        response = client.post("/v1/recordings", json=payload, headers=_BEARER_HEADERS)

    assert response.status_code == 201
    assert response.json() == {"id": str(recording_id)}
    clock.now.assert_called_once_with(UTC)
    session_mock.scalar.assert_awaited_once()
    lookup = session_mock.scalar.await_args.args[0]
    assert "users.firebase_uid" in str(lookup)
    assert lookup.compile().params == {"firebase_uid_1": "firebase-user-1"}
    session_mock.add.assert_called_once()
    recording = cast(Recording, session_mock.add.call_args.args[0])
    assert recording.user_id == owner.id
    assert recording.started_at == started_at
    assert recording.timezone == "America/Los_Angeles"
    assert recording.title == title
    assert recording.status is RecordingStatus.RECORDING
    session_mock.flush.assert_awaited_once_with()
    session_mock.commit.assert_awaited_once_with()


def test_start_recording_requires_authentication(session_mock: MagicMock) -> None:
    """Reject unauthenticated requests before looking up an owner."""
    with TestClient(app) as client:
        response = client.post("/v1/recordings", json=_START_REQUEST)

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    session_mock.scalar.assert_not_awaited()
    session_mock.add.assert_not_called()
    session_mock.commit.assert_not_awaited()


def test_start_recording_rejects_invalid_token(
    session_mock: MagicMock, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Return a generic 401 before querying Neon when token verification fails."""
    verify_token = MagicMock(
        side_effect=InvalidAuthenticationTokenError("Firebase rejected the test token")
    )
    monkeypatch.setattr(auth_dependencies, "verify_google_id_token", verify_token)

    with TestClient(app) as client:
        response = client.post(
            "/v1/recordings",
            json=_START_REQUEST,
            headers={"Authorization": "Bearer invalid-test-token"},
        )

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    assert response.json() == {"detail": "Authentication credentials are invalid"}
    verify_token.assert_called_once_with("invalid-test-token")
    session_mock.scalar.assert_not_awaited()
    session_mock.add.assert_not_called()
    session_mock.commit.assert_not_awaited()


def test_start_recording_requires_memriva_account(session_mock: MagicMock) -> None:
    """Tell a verified Firebase user to initialize their Memriva account."""
    session_mock.scalar.return_value = None

    with TestClient(app) as client:
        response = client.post(
            "/v1/recordings", json=_START_REQUEST, headers=_BEARER_HEADERS
        )

    assert response.status_code == 409
    assert response.json() == {"detail": "Initialize your Memriva account"}
    session_mock.add.assert_not_called()
    session_mock.commit.assert_not_awaited()


@pytest.mark.parametrize(
    ("field", "invalid_value"),
    [
        ("started_at", "2026-12-02T17:00:00Z"),
        ("timezone", "America/Does_Not_Exist"),
        ("timezone", "../UTC"),
        ("title", 123),
        ("user_id", "0193c889-5180-7200-a42b-8384108a30a0"),
    ],
)
def test_start_recording_rejects_invalid_metadata(
    session_mock: MagicMock, field: str, invalid_value: object
) -> None:
    """Reject invalid metadata and attempts to supply server-owned fields."""
    payload: dict[str, object] = {**_START_REQUEST, field: invalid_value}

    with TestClient(app) as client:
        response = client.post("/v1/recordings", json=payload, headers=_BEARER_HEADERS)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", field]
    session_mock.scalar.assert_awaited_once()
    session_mock.add.assert_not_called()
    session_mock.commit.assert_not_awaited()


def test_start_recording_reports_multiple_field_errors(session_mock: MagicMock) -> None:
    """Report a missing timezone and a mistyped title in the same response."""
    with TestClient(app) as client:
        response = client.post(
            "/v1/recordings", json={"title": 123}, headers=_BEARER_HEADERS
        )

    assert response.status_code == 422
    assert {tuple(error["loc"]) for error in response.json()["detail"]} == {
        ("body", "timezone"),
        ("body", "title"),
    }
    session_mock.add.assert_not_called()
    session_mock.commit.assert_not_awaited()


def test_start_recording_rejects_malformed_json(session_mock: MagicMock) -> None:
    """Reject malformed JSON before accessing the recording owner's account."""
    with TestClient(app) as client:
        response = client.post(
            "/v1/recordings",
            content='{"timezone":',
            headers={**_BEARER_HEADERS, "Content-Type": "application/json"},
        )

    assert response.status_code == 422
    assert response.json()["detail"][0]["type"] == "json_invalid"
    session_mock.scalar.assert_not_awaited()
    session_mock.add.assert_not_called()
    session_mock.commit.assert_not_awaited()


@pytest.mark.parametrize("operation", ["scalar", "flush", "commit"])
def test_start_recording_returns_generic_error_on_database_failure(
    session_mock: MagicMock, operation: str
) -> None:
    """Withhold the success response if lookup, insertion, or commit fails."""

    async def flush() -> None:
        recording = cast(Recording, session_mock.add.call_args.args[0])
        recording.id = uuid7()

    session_mock.flush.side_effect = flush
    failing_call = cast(AsyncMock, getattr(session_mock, operation))
    failing_call.side_effect = OperationalError(
        None, None, RuntimeError("Internal database failure details")
    )

    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.post(
            "/v1/recordings", json=_START_REQUEST, headers=_BEARER_HEADERS
        )

    failing_call.assert_awaited_once()
    assert response.status_code == 500
    assert response.text == "Internal Server Error"
