from unittest import mock

import pytest
from alembic import command
from alembic import context as alembic_context
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import text

_original_run_migrations = alembic_context.run_migrations


def _quote_identifier(identifier: str) -> str:
    return f'"{identifier.replace(chr(34), chr(34) * 2)}"'


def _upgrade_head_for_url(database_url: str) -> str:
    alembic_cfg = Config("alembic.ini")
    alembic_cfg.set_main_option("sqlalchemy.url", database_url)
    alembic_cfg.set_main_option("tenant_url", database_url)
    command.upgrade(alembic_cfg, "head")
    return ScriptDirectory.from_config(alembic_cfg).get_current_head()  # type: ignore[return-value]


def test_upgrade_head_migrates_every_tenant_schema(engine):
    database_url = engine.url.render_as_string(hide_password=False)
    head_revision = _upgrade_head_for_url(database_url)
    tenant_schemas = ["tenant_alpha", "tenant_beta"]

    with engine.connect() as connection:
        for index, schema_name in enumerate(tenant_schemas, start=1):
            connection.execute(text(f"CREATE SCHEMA {_quote_identifier(schema_name)}"))
            connection.execute(
                text(
                    """
                    INSERT INTO public.organization (id, name, slug, schema_name, ready)
                    VALUES (:id, :name, :slug, :schema_name, false)
                    """
                ),
                {
                    "id": 999 + index,
                    "name": schema_name,
                    "slug": schema_name,
                    "schema_name": schema_name,
                },
            )
        connection.commit()

    _upgrade_head_for_url(database_url)

    with engine.connect() as connection:
        for schema_name in tenant_schemas:
            alembic_version_table = connection.execute(
                text("SELECT to_regclass(:table_name)"),
                {"table_name": f"{schema_name}.alembic_version"},
            ).scalar()
            assert alembic_version_table is not None

            organization_table = connection.execute(
                text("SELECT to_regclass(:table_name)"),
                {"table_name": f"{schema_name}.organization"},
            ).scalar()
            assert organization_table is not None

            version = connection.execute(
                text(
                    f"SELECT version_num FROM {_quote_identifier(schema_name)}.alembic_version"
                )
            ).scalar()
            assert version == head_revision
