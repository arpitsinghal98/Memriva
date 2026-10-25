# Memriva Server

FastAPI backend for Memriva.

## Development

Install dependencies:

```bash
uv sync
```

Create the local environment file and add the Firebase service-account values:

```bash
cp .env.example .env
```

Run the API:

```bash
uv run uvicorn main:app --reload
```

Run all quality checks:

```bash
uv run ruff format --check .
uv run ruff check .
uv run ty check
uv run pytest
```
