from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, text
from sqlalchemy import pool
from sqlalchemy.engine import Connection
from core.models.commons.database import Base

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
from core.conf import settings

config = context.config

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support


target_metadata = Base.metadata  # type: ignore


# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("tenant_url", settings.DATABASE_URL)

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    schema_name = config.get_main_option("search_path")
    tenant_url = config.get_main_option("tenant_url", settings.DATABASE_URL)
    configuration = config.get_section(config.config_ini_section)
    configuration["sqlalchemy.url"] = tenant_url  # type: ignore
    connectable = engine_from_config(
        configuration,  # type: ignore
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        with connection.begin():
            is_autogenerate = _is_autogenerate_run()
            schema_names = _get_target_schema_names(
                connection, schema_name, is_autogenerate
            )
            for current_schema_name in schema_names:
                print(f"Running migrations for {current_schema_name}...")

                _set_connection_schema(connection, current_schema_name)

                context.configure(
                    connection=connection,
                    target_metadata=target_metadata,
                    version_table_schema=(
                        None if is_autogenerate else current_schema_name
                    ),
                    include_schemas=not is_autogenerate,
                )

                with context.begin_transaction():
                    context.run_migrations()

        # Return default schema after migration run.
        connection.dialect.default_schema_name = "public"


def _set_connection_schema(connection: Connection, schema_name: str) -> None:
    quoted_schema_name = connection.dialect.identifier_preparer.quote_identifier(
        schema_name
    )
    connection.execute(text(f"SET search_path TO {quoted_schema_name}"))
    connection.dialect.default_schema_name = schema_name


def _get_target_schema_names(
    connection: Connection, schema_name: str | None, is_autogenerate: bool
) -> list[str]:
    if schema_name:
        return [schema_name]

    # Revision autogenerate should compare only one schema.
    # When include_schemas is enabled across all tenants, Alembic compares the same
    # metadata against every tenant and starts generating large destructive diffs.
    if is_autogenerate:
        return [settings.PUBLIC_SCHEMA_NAME]

    tenant_schema_names = _get_tenant_schema_names(connection)
    return list(set([settings.PUBLIC_SCHEMA_NAME, *tenant_schema_names]))


def _is_autogenerate_run() -> bool:
    cmd_opts = getattr(config, "cmd_opts", None)
    return bool(getattr(cmd_opts, "autogenerate", False))


def _get_tenant_schema_names(connection: Connection) -> list[str]:
    organization_table_exists = connection.execute(
        text("SELECT to_regclass('public.organization')")
    ).scalar()
    if not organization_table_exists:
        return []

    result = connection.execute(
        text(
            """
            SELECT DISTINCT o.schema_name
            FROM public.organization o
            JOIN pg_catalog.pg_namespace n
                ON LOWER(n.nspname) = LOWER(o.schema_name)
            ORDER BY o.schema_name
            """
        ),
        {"public_schema": settings.PUBLIC_SCHEMA_NAME},
    )
    return list(result.scalars())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
