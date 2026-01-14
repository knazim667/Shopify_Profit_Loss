from datetime import date

from sqlalchemy import Date, DateTime, Integer, Numeric, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class PostexTransaction(Base):
    __tablename__ = "postex_transactions"
    __table_args__ = (
        UniqueConstraint("order_ref_number", "tracking_number", name="uq_postex_order_tracking"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    order_ref_number: Mapped[str] = mapped_column(String(64), index=True)
    tracking_number: Mapped[str | None] = mapped_column(String(128), nullable=True)
    status_raw: Mapped[str | None] = mapped_column(String(64), nullable=True)
    cod_amount_pkr: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    shipping_charges_pkr: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    gst_pkr: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    deduction_pkr: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    net_amount_pkr: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    txn_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    created_at: Mapped[object] = mapped_column(DateTime(timezone=True), server_default=func.now())
