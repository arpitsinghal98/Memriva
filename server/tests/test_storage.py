"""Test R2 settings and storage operations without contacting Cloudflare."""

from __future__ import annotations

import asyncio
from io import BytesIO
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest
from boto3.session import Session
from botocore.exceptions import ClientError
from botocore.response import StreamingBody
from botocore.stub import Stubber
from pydantic import ValidationError

from storage import R2Settings, R2Storage, get_r2_storage

if TYPE_CHECKING:
    from pathlib import Path

    from mypy_boto3_s3 import S3Client


@pytest.fixture
def s3_client() -> S3Client:
    """Build an S3 client with local credentials for use with Stubber."""
    return Session().client(
        "s3",
        endpoint_url="https://storage.example.invalid",
        aws_access_key_id="test-access-key",
        aws_secret_access_key="test-secret-key",
        region_name="auto",
    )


def test_get_r2_storage_loads_settings_and_reuses_client(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Pass the configured R2 endpoint and credentials to the S3 SDK once."""
    monkeypatch.setenv("R2_BUCKET", "test-bucket")
    monkeypatch.setenv("R2_ENDPOINT_URL", "https://storage.example.invalid")
    monkeypatch.setenv("R2_ACCESS_KEY_ID", "test-access-key")
    monkeypatch.setenv("R2_SECRET_ACCESS_KEY", "test-secret-key")
    session = Mock(spec=Session)
    monkeypatch.setattr("storage.Session", Mock(return_value=session))
    get_r2_storage.cache_clear()

    try:
        storage = get_r2_storage()

        assert get_r2_storage() is storage
        session.client.assert_called_once_with(
            "s3",
            endpoint_url="https://storage.example.invalid",
            aws_access_key_id="test-access-key",
            aws_secret_access_key="test-secret-key",
            region_name="auto",
        )
    finally:
        get_r2_storage.cache_clear()


def test_r2_settings_reject_blank_credentials(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Fail locally if a developer leaves the example credentials blank."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("R2_BUCKET", "test-bucket")
    monkeypatch.setenv("R2_ENDPOINT_URL", "https://storage.example.invalid")
    monkeypatch.setenv("R2_ACCESS_KEY_ID", "")
    monkeypatch.setenv("R2_SECRET_ACCESS_KEY", "")

    with pytest.raises(ValidationError) as error:
        R2Settings()

    assert {entry["loc"] for entry in error.value.errors()} == {
        ("R2_ACCESS_KEY_ID",),
        ("R2_SECRET_ACCESS_KEY",),
    }


def test_r2_storage_uploads_and_downloads_object(s3_client: S3Client) -> None:
    """Send the bytes and media type to S3 and close the downloaded stream."""
    storage = R2Storage(s3_client, "test-bucket")
    key = "recordings/test/0.m4a"
    data = b"audio data"
    media_type = "audio/mp4"
    stream = BytesIO(data)

    with Stubber(s3_client) as stubber:
        stubber.add_response(
            "put_object",
            {},
            {
                "Bucket": "test-bucket",
                "Key": key,
                "Body": data,
                "ContentType": media_type,
            },
        )
        stubber.add_response(
            "get_object",
            {"Body": StreamingBody(stream, len(data))},
            {"Bucket": "test-bucket", "Key": key},
        )

        asyncio.run(storage.upload(key, data, media_type))
        assert asyncio.run(storage.download(key)) == data
        assert stream.closed
        stubber.assert_no_pending_responses()


def test_r2_storage_propagates_upload_error(s3_client: S3Client) -> None:
    """Surface a failed S3 write to the calling service."""
    storage = R2Storage(s3_client, "test-bucket")

    with Stubber(s3_client) as stubber:
        stubber.add_client_error("put_object", service_error_code="AccessDenied")

        with pytest.raises(ClientError, match="AccessDenied"):
            asyncio.run(storage.upload("recordings/test/0.m4a", b"audio", "audio/mp4"))

        stubber.assert_no_pending_responses()
