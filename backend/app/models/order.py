from datetime import date

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    date: Mapped[date | None] = mapped_column(Date, nullable=True)
    order_number: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    amount_pkr: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    qty_total: Mapped[int] = mapped_column(Integer, default=0)

    customer_id: Mapped[int | None] = mapped_column(ForeignKey("customers.id"), nullable=True)
    customer_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    city: Mapped[str | None] = mapped_column(String(255), nullable=True)

    tracking_number: Mapped[str | None] = mapped_column(String(128), nullable=True)
    delivery_status: Mapped[str | None] = mapped_column(String(32), nullable=True)
    payment_status: Mapped[str | None] = mapped_column(String(32), nullable=True)
    financial_status: Mapped[str | None] = mapped_column(String(32), nullable=True)
    is_canceled: Mapped[bool] = mapped_column(Boolean, default=False)

    cod_amount_pkr: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    shipping_charges_pkr: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    gst_pkr: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    deduction_pkr: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    return_loss_pkr: Mapped[float] = mapped_column(Numeric(12, 2), default=0)

    stock_decremented: Mapped[bool] = mapped_column(Boolean, default=False)
    stock_returned: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[object] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[object] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    customer = relationship("Customer", back_populates="orders")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
