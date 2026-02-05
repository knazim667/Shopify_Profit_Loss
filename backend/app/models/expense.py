from datetime import date

from sqlalchemy import Date, DateTime, Integer, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Expense(Base):
    __tablename__ = "expenses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    date: Mapped[date | None] = mapped_column(Date, nullable=True)
    category: Mapped[str] = mapped_column(String(64))
    amount_pkr: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    invoice_amount_pkr: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    bank_amount_pkr: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    adjustment_pkr: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    note: Mapped[str | None] = mapped_column(String(255), nullable=True)
    platform: Mapped[str | None] = mapped_column(String(64), nullable=True)
    reference_id: Mapped[str | None] = mapped_column(String(32), nullable=True)
    fx_rate: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    amount_usd: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    created_at: Mapped[object] = mapped_column(DateTime(timezone=True), server_default=func.now())
