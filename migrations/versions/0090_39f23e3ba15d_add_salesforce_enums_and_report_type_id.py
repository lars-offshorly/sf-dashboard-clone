"""Squash Salesforce enum additions + report_type_id column

Revision ID: d41fbd2c4e5f
Revises: 599bd7c8ff41
Create Date: 2025-05-21 12:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "d41fbd2c4e5f"
down_revision = "599bd7c8ff41"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1) Add Salesforce enum values
    op.execute(
        "ALTER TYPE widgettemplateuid ADD VALUE IF NOT EXISTS 'SALESFORCE_NON_CUSTOMER';"
    )
    op.execute(
        "ALTER TYPE widgettemplateuid ADD VALUE IF NOT EXISTS 'SALESFORCE_MEETING_LEADS';"
    )
    op.execute(
        "ALTER TYPE widgettemplateuid ADD VALUE IF NOT EXISTS 'SALESFORCE_CONVERTED_LEADS_PER_SOURCE';"
    )
    op.execute(
        "ALTER TYPE widgettemplateuid ADD VALUE IF NOT EXISTS 'SALESFORCE_CONVERTED_LEADS_PER_SALES_REP';"
    )
    op.execute(
        "ALTER TYPE widgettemplateuid ADD VALUE IF NOT EXISTS 'SALESFORCE_SQL_LEADS';"
    )
    op.execute(
        "ALTER TYPE widgettemplateuid ADD VALUE IF NOT EXISTS 'SALESFORCE_LEAD_COUNT';"
    )
    op.execute(
        "ALTER TYPE widgettemplateuid ADD VALUE IF NOT EXISTS 'SALESFORCE_KICK_OFF_PER_MONTH';"
    )
    op.execute(
        "ALTER TYPE widgettemplateuid ADD VALUE IF NOT EXISTS 'SALESFORCE_CONVERSION_DEALS_WON_TO_CLOSE';"
    )
    op.execute(
        "ALTER TYPE widgettemplateuid ADD VALUE IF NOT EXISTS 'SALESFORCE_DEALS_WON_PER_MONTH';"
    )
    op.execute(
        "ALTER TYPE widgettemplateuid ADD VALUE IF NOT EXISTS 'SALESFORCE_LEAD_COUNT_TOTAL';"
    )
    op.execute(
        "ALTER TYPE widgettemplateuid ADD VALUE IF NOT EXISTS 'SALESFORCE_SQL_LEADS_TOTAL';"
    )
    op.execute(
        "ALTER TYPE widgettemplateuid ADD VALUE IF NOT EXISTS 'SALESFORCE_MEETING_LEADS_TOTAL';"
    )
    op.execute(
        "ALTER TYPE widgettemplateuid ADD VALUE IF NOT EXISTS 'SALESFORCE_NON_CUSTOMERS_TOTAL';"
    )
    op.execute(
        "ALTER TYPE widgettemplateuid ADD VALUE IF NOT EXISTS 'SALESFORCE_INITIAL_PAYMENT_OPPS_TOTAL_PAID_SUM';"
    )
    op.execute(
        "ALTER TYPE widgettemplateuid ADD VALUE IF NOT EXISTS 'SALESFORCE_PIPELINE_IDENTIFIED';"
    )
    op.execute(
        "ALTER TYPE widgettemplateuid ADD VALUE IF NOT EXISTS 'SALESFORCE_PIPELINE_VALIDATED';"
    )
    op.execute(
        "ALTER TYPE widgettemplateuid ADD VALUE IF NOT EXISTS 'SALESFORCE_PIPELINE_COST_PROPOSAL';"
    )
    op.execute(
        "ALTER TYPE widgettemplateuid ADD VALUE IF NOT EXISTS 'SALESFORCE_PIPELINE_KICK_OFF';"
    )
    op.execute(
        "ALTER TYPE widgettemplateuid ADD VALUE IF NOT EXISTS 'SALESFORCE_PIPELINE_CLOSED_WON';"
    )
    op.execute(
        "ALTER TYPE widgettemplateuid ADD VALUE IF NOT EXISTS 'SALESFORCE_PIPELINE_PROGRESS';"
    )
    op.execute(
        "ALTER TYPE widgettemplateuid ADD VALUE IF NOT EXISTS 'SALESFORCE_COST_PROPOSAL_PER_SOURCE';"
    )
    op.execute(
        "ALTER TYPE widgettemplateuid ADD VALUE IF NOT EXISTS 'SALESFORCE_CONVERTED_PER_LEAD_SOURCE';"
    )

    # 2) Add report_type_id column to widget table
    op.add_column(
        "widget",
        sa.Column("report_type_id", sa.Integer(), nullable=True),
    )


def downgrade() -> None:
    # 1) Remove report_type_id column
    op.drop_column("widget", "report_type_id")

    # 2) (Optional) Removing enum values isn’t supported pre-Postgres15,
    #    so we leave those in place.
