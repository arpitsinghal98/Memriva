#!/bin/sh
set -eu

cd "$(dirname "$0")"

uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked ty check --error-on-warning .

# The test suite uses mocks and needs placeholder settings at import time.
FIREBASE_PROJECT_ID=memriva-test \
FIREBASE_CLIENT_EMAIL=tests@example.invalid \
FIREBASE_PRIVATE_KEY=placeholder \
DATABASE_URL=postgresql://test:test@127.0.0.1:1/test \
DATABASE_MIGRATION_URL=postgresql://test:test@127.0.0.1:1/test \
    uv run --locked pytest
