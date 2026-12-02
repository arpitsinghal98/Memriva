"""Store and retrieve private objects in Cloudflare R2."""

from __future__ import annotations

from functools import lru_cache
from typing import TYPE_CHECKING

from boto3.session import Session
from fastapi.concurrency import run_in_threadpool
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

if TYPE_CHECKING:
    from mypy_boto3_s3 import S3Client


class R2Settings(BaseSettings):
    """Load the bucket and S3 credentials when storage is first needed."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
        frozen=True,
        hide_input_in_errors=True,
    )

    bucket: str = Field(validation_alias="R2_BUCKET", min_length=1)
    endpoint_url: str = Field(validation_alias="R2_ENDPOINT_URL", min_length=1)
    access_key_id: SecretStr = Field(validation_alias="R2_ACCESS_KEY_ID", min_length=1)
    secret_access_key: SecretStr = Field(
        validation_alias="R2_SECRET_ACCESS_KEY", min_length=1
    )


class R2Storage:
    """Run blocking S3 operations off the backend's async event loop."""

    def __init__(self, client: S3Client, bucket: str) -> None:
        self._client = client
        self._bucket = bucket

    async def upload(self, key: str, data: bytes, media_type: str) -> None:
        """Write one object and wait for R2 to acknowledge it."""
        await run_in_threadpool(
            self._client.put_object,
            Bucket=self._bucket,
            Key=key,
            Body=data,
            ContentType=media_type,
        )

    async def download(self, key: str) -> bytes:
        """Read an object's bytes for processing."""
        return await run_in_threadpool(self._download, key)

    def _download(self, key: str) -> bytes:
        body = self._client.get_object(Bucket=self._bucket, Key=key)["Body"]
        try:
            return body.read()
        finally:
            body.close()


@lru_cache(maxsize=1)
def get_r2_storage() -> R2Storage:
    """Create and reuse an R2 client with the configured bucket and credentials."""
    settings = R2Settings()
    client = Session().client(
        "s3",
        endpoint_url=settings.endpoint_url,
        aws_access_key_id=settings.access_key_id.get_secret_value(),
        aws_secret_access_key=settings.secret_access_key.get_secret_value(),
        region_name="auto",
    )
    return R2Storage(client, settings.bucket)
