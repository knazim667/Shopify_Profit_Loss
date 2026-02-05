"""add facebook statement transactions table

Revision ID: 0004_facebook_statement_txns
Revises: 0003_expense_reconcile
Create Date: 2026-02-05 00:00:00.000000
"""

from alembic import op
import sqlalchemy as sa

revision = "0004_facebook_statement_txns"
down_revision = "0003_expense_reconcile"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "facebook_statement_txns",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("reference_id", sa.String(length=32), nullable=False),
        sa.Column("amount_pkr", sa.Numeric(12, 2), nullable=False, server_default=sa.text("0")),
        sa.Column("txn_date", sa.Date(), nullable=True),
        sa.Column("description", sa.String(length=255), nullable=True),
        sa.Column("source_filename", sa.String(length=255), nullable=True),
        sa.Column("matched_expense_id", sa.Integer(), sa.ForeignKey("expenses.id"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index(
        "ix_fb_stmt_ref_amount_date",
        "facebook_statement_txns",
        ["reference_id", "amount_pkr", "txn_date"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("ix_fb_stmt_ref_amount_date", table_name="facebook_statement_txns")
    op.drop_table("facebook_statement_txns")
