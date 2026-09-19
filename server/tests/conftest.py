"""Provide shared configuration for the Memriva server test suite."""

import pytest


@pytest.fixture
def anyio_backend() -> str:
    """Run asynchronous tests on the backend used by SQLAlchemy."""
    return "asyncio"
