"""add expense reconciliation fields

Revision ID: 0003_expense_reconcile
Revises: 0002_add_order_status_fields
Create Date: 2026-01-29 00:00:00.000000
"""

from alembic import op
import sqlalchemy as sa

revision = "0003_expense_reconcile"
down_revision = "0002_add_order_status_fields"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("expenses", sa.Column("invoice_amount_pkr", sa.Numeric(12, 2), nullable=True))
    op.add_column("expenses", sa.Column("bank_amount_pkr", sa.Numeric(12, 2), nullable=True))
    op.add_column("expenses", sa.Column("adjustment_pkr", sa.Numeric(12, 2), nullable=True))
    op.add_column("expenses", sa.Column("reference_id", sa.String(length=32), nullable=True))


def downgrade() -> None:
    op.drop_column("expenses", "reference_id")
    op.drop_column("expenses", "adjustment_pkr")
    op.drop_column("expenses", "bank_amount_pkr")
    op.drop_column("expenses", "invoice_amount_pkr")
