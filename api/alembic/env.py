from logging.config import fileConfig

from sqlalchemy import create_engine, pool

from alembic import context
from db.connection import settings
from db.tables import BaseTable

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = BaseTable.metadata

database_uri = config.attributes.get("database_uri", settings.database_uri)


def run_migrations_offline() -> None:
    context.configure(
        url=database_uri,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        # SQLite can't ALTER most things, so batch mode recreates the table to avoid
        render_as_batch=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = create_engine(database_uri, poolclass=pool.NullPool)

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            render_as_batch=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
