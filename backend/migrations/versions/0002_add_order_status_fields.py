"""add order status fields

Revision ID: 0002_add_order_status_fields
Revises: 0001_create_core_tables
Create Date: 2026-01-13 00:00:00.000000
"""

from alembic import op
import sqlalchemy as sa

revision = "0002_add_order_status_fields"
down_revision = "0001_create_core_tables"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("orders", sa.Column("financial_status", sa.String(length=32), nullable=True))
    op.add_column(
        "orders",
        sa.Column("is_canceled", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )


def downgrade() -> None:
    op.drop_column("orders", "is_canceled")
    op.drop_column("orders", "financial_status")
