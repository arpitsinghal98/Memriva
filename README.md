# Memriva

**Capture everything. Recall anything.**

Memriva is an early-stage, privacy-conscious note-taking and personal knowledge
application. The initial product will focus on reliable note and voice capture,
then grow into a personal second brain with transcription, semantic search, and
AI-assisted recall.

## Status

Memriva is currently in foundation development. The repository contains the
first tested FastAPI server with liveness and readiness endpoints. The mobile
client, authentication, persistence, billing, and AI features are planned but
not implemented yet.

## Planned architecture

- **Client:** React Native with Expo and TypeScript
- **API:** Python 3.13 with FastAPI
- **AI layer:** PydanticAI where agent behavior is needed
- **Database:** Neon Postgres with pgvector
- **Authentication:** Logto
- **Billing and entitlements:** Qonversion with server-owned entitlement state
- **Object storage:** S3-compatible storage such as Cloudflare R2
- **Models:** Open-source transcription, embedding, and language models

The repository is a monorepo organized around two clear boundaries:

```text
memriva/
├── client/        # Mobile first; web and desktop can be added later
└── server/        # FastAPI API, background worker, and domain modules
```

Only folders with working code are created. The `client/` and worker structure
will be introduced when their implementation begins.

## Current server structure

```text
server/
├── api/
│   └── main.py
├── core/
│   └── config.py
├── tests/
│   └── test_health.py
├── .env.example
├── pyproject.toml
└── uv.lock
```

## Getting started

### Requirements

- Python 3.13
- [uv](https://docs.astral.sh/uv/)

### Install dependencies

```bash
cd server
uv sync
```

### Configure the environment

```bash
cp .env.example .env
```

The default development values are enough to run the current server. Real
secrets must only go in `.env`, which is ignored by Git.

### Run the API

```bash
uv run uvicorn api.main:app --reload
```

Useful local URLs:

- API documentation: <http://127.0.0.1:8000/docs>
- Liveness: <http://127.0.0.1:8000/health/live>
- Readiness: <http://127.0.0.1:8000/health/ready>

### Run quality checks

```bash
uv run ruff check .
uv run ruff format --check .
uv run python -m pytest
```

## Near-term roadmap

1. Add application configuration and structured logging.
2. Connect Neon using SQLAlchemy and Alembic migrations.
3. Integrate Logto and validate access tokens in FastAPI.
4. Implement user provisioning and ownership-safe note operations.
5. Add durable background jobs for transcription and AI processing.
6. Generate a typed TypeScript client from FastAPI's OpenAPI schema.
7. Build the React Native mobile client.

## Development principles

- Prefer simple boundaries over premature microservices.
- Keep the server authoritative for synchronized data and entitlements.
- Isolate long-running AI work from normal API requests.
- Use open standards and provider-neutral interfaces where practical.
- Add abstractions and folders only when a real responsibility requires them.
