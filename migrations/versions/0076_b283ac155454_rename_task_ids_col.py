"""rename task_ids col

Revision ID: b283ac155454
Revises: f33e9a60d612
Create Date: 2024-09-30 09:42:48.451731

"""
import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "b283ac155454"
down_revision = "f33e9a60d612"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.alter_column("dashboard_user", "task_ids", new_column_name="external_data")


def downgrade() -> None:
    op.alter_column("dashboard_user", "external_data", new_column_name="task_ids")
