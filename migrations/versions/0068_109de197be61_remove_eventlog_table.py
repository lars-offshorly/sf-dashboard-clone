"""Remove EventLog table

Revision ID: 109de197be61
Revises: 7b28b7fdde1e
Create Date: 2024-06-11 09:08:51.356101

"""
import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "109de197be61"
down_revision = "7b28b7fdde1e"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_table("event_log")


def downgrade() -> None:
    pass
