"""Configure Alembic to run Memriva migrations against the direct Neon URL."""

import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import create_async_engine

from core.config import get_database_settings
from core.models import metadata as model_metadata

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = model_metadata


def require_migration_database_url() -> str:
    """Return the direct database URL reserved for schema migrations.

    Returns:
        A SQLAlchemy-compatible direct PostgreSQL connection URL.

    Raises:
        RuntimeError: If ``DATABASE_MIGRATION_URL`` is not configured.
    """
    database_url = get_database_settings().migration_url
    if not database_url:
        raise RuntimeError("DATABASE_MIGRATION_URL is required to run migrations")
    return database_url


def run_migrations_offline() -> None:
    """Generate migration SQL without opening a database connection."""
    context.configure(
        url=require_migration_database_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        compare_server_default=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    """Run pending migrations through an established synchronous connection.

    Args:
        connection: Synchronous connection supplied by SQLAlchemy's async bridge.
    """
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
        compare_server_default=True,
    )

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """Open a direct async connection, run migrations, and dispose the engine."""
    connectable = create_async_engine(
        require_migration_database_url(),
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_online() -> None:
    """Run online migrations from Alembic's synchronous command entry point."""
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
