"""add default org

Revision ID: 958dd1aa3985
Revises: d6bed856be2f
Create Date: 2026-03-23 10:20:55.037849

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "958dd1aa3985"
down_revision = "d6bed856be2f"
branch_labels = None
depends_on = None


def upgrade() -> None:
    connection = op.get_bind()
    current_schema = connection.execute(sa.text("SELECT current_schema()")).scalar()
    if current_schema != "public":
        return

    connection.execute(
        sa.text(
            """
            INSERT INTO public.organization (name, slug, schema_name, ready)
            VALUES (:name, :slug, :schema_name, true)
            ON CONFLICT (schema_name)
            DO UPDATE SET ready = EXCLUDED.ready
            """
        ),
        {
            "name": "sourcefit",
            "slug": "public",
            "schema_name": "public",
        },
    )


def downgrade() -> None:
    # Keep data migration downgrade as no-op to avoid deleting tenant records.
    pass
