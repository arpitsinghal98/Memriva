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

From the repository root, install the backend pre-commit hook once per checkout:

```bash
uv run --locked --project server pre-commit install
```

The hook runs Ruff lint and formatting, type checking, and tests with the
coverage threshold when a commit touches the backend. GitHub Actions runs the
same checks for pull requests targeting `main` and pushes to `main`.

Run the checks manually from the repository root:

```bash
sh server/check.sh
```

The test command supplies placeholder settings for Firebase and Neon.
