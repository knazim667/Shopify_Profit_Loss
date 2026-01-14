"""create core tables

Revision ID: 0001_create_core_tables
Revises:
Create Date: 2025-01-11 00:00:00.000000
"""

from alembic import op
import sqlalchemy as sa

revision = "0001_create_core_tables"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "customers",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=True),
        sa.Column("phone", sa.String(length=64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    op.create_table(
        "products",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("sku", sa.String(length=64), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("variant", sa.String(length=255), nullable=False),
        sa.Column("qty_on_hand", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("cogs_pkr", sa.Numeric(12, 2), nullable=False, server_default=sa.text("0")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.UniqueConstraint("sku", name="uq_products_sku"),
    )
    op.create_index("ix_products_sku", "products", ["sku"], unique=True)

    op.create_table(
        "orders",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("date", sa.Date(), nullable=True),
        sa.Column("order_number", sa.String(length=64), nullable=False),
        sa.Column("amount_pkr", sa.Numeric(12, 2), nullable=False, server_default=sa.text("0")),
        sa.Column("qty_total", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("customer_id", sa.Integer(), sa.ForeignKey("customers.id"), nullable=True),
        sa.Column("customer_name", sa.String(length=255), nullable=True),
        sa.Column("city", sa.String(length=255), nullable=True),
        sa.Column("tracking_number", sa.String(length=128), nullable=True),
        sa.Column("delivery_status", sa.String(length=32), nullable=True),
        sa.Column("payment_status", sa.String(length=32), nullable=True),
        sa.Column("cod_amount_pkr", sa.Numeric(12, 2), nullable=False, server_default=sa.text("0")),
        sa.Column("shipping_charges_pkr", sa.Numeric(12, 2), nullable=False, server_default=sa.text("0")),
        sa.Column("gst_pkr", sa.Numeric(12, 2), nullable=False, server_default=sa.text("0")),
        sa.Column("deduction_pkr", sa.Numeric(12, 2), nullable=False, server_default=sa.text("0")),
        sa.Column("return_loss_pkr", sa.Numeric(12, 2), nullable=False, server_default=sa.text("0")),
        sa.Column("stock_decremented", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("stock_returned", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.UniqueConstraint("order_number", name="uq_orders_order_number"),
    )
    op.create_index("ix_orders_order_number", "orders", ["order_number"], unique=True)

    op.create_table(
        "order_items",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("order_id", sa.Integer(), sa.ForeignKey("orders.id"), nullable=False),
        sa.Column("sku", sa.String(length=64), nullable=True),
        sa.Column("title", sa.String(length=255), nullable=True),
        sa.Column("variant", sa.String(length=255), nullable=True),
        sa.Column("quantity", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("line_total_pkr", sa.Numeric(12, 2), nullable=False, server_default=sa.text("0")),
    )

    op.create_table(
        "postex_transactions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("order_ref_number", sa.String(length=64), nullable=False),
        sa.Column("tracking_number", sa.String(length=128), nullable=True),
        sa.Column("status_raw", sa.String(length=64), nullable=True),
        sa.Column("cod_amount_pkr", sa.Numeric(12, 2), nullable=False, server_default=sa.text("0")),
        sa.Column("shipping_charges_pkr", sa.Numeric(12, 2), nullable=False, server_default=sa.text("0")),
        sa.Column("gst_pkr", sa.Numeric(12, 2), nullable=False, server_default=sa.text("0")),
        sa.Column("deduction_pkr", sa.Numeric(12, 2), nullable=False, server_default=sa.text("0")),
        sa.Column("net_amount_pkr", sa.Numeric(12, 2), nullable=False, server_default=sa.text("0")),
        sa.Column("txn_date", sa.Date(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.UniqueConstraint("order_ref_number", "tracking_number", name="uq_postex_order_tracking"),
    )
    op.create_index("ix_postex_order_ref", "postex_transactions", ["order_ref_number"], unique=False)

    op.create_table(
        "expenses",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("date", sa.Date(), nullable=True),
        sa.Column("category", sa.String(length=64), nullable=False),
        sa.Column("amount_pkr", sa.Numeric(12, 2), nullable=False, server_default=sa.text("0")),
        sa.Column("note", sa.String(length=255), nullable=True),
        sa.Column("platform", sa.String(length=64), nullable=True),
        sa.Column("fx_rate", sa.Numeric(12, 2), nullable=True),
        sa.Column("amount_usd", sa.Numeric(12, 2), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    op.create_table(
        "import_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("source", sa.String(length=64), nullable=False),
        sa.Column("filename", sa.String(length=255), nullable=True),
        sa.Column("success", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("warnings", sa.Text(), nullable=True),
        sa.Column("imported_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("import_logs")
    op.drop_table("expenses")
    op.drop_index("ix_postex_order_ref", table_name="postex_transactions")
    op.drop_table("postex_transactions")
    op.drop_table("order_items")
    op.drop_index("ix_orders_order_number", table_name="orders")
    op.drop_table("orders")
    op.drop_index("ix_products_sku", table_name="products")
    op.drop_table("products")
    op.drop_table("customers")
