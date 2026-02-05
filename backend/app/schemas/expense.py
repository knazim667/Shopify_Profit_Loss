from __future__ import annotations

from datetime import date as dt_date

from pydantic import BaseModel, ConfigDict


class ExpenseBase(BaseModel):
    date: dt_date | None = None
    category: str
    amount_pkr: float = 0
    invoice_amount_pkr: float | None = None
    bank_amount_pkr: float | None = None
    adjustment_pkr: float | None = None
    note: str | None = None
    platform: str | None = None
    reference_id: str | None = None
    fx_rate: float | None = None
    amount_usd: float | None = None


class ExpenseCreate(ExpenseBase):
    pass


class ExpenseUpdate(BaseModel):
    date: dt_date | None = None
    category: str | None = None
    amount_pkr: float | None = None
    invoice_amount_pkr: float | None = None
    bank_amount_pkr: float | None = None
    adjustment_pkr: float | None = None
    note: str | None = None
    platform: str | None = None
    reference_id: str | None = None
    fx_rate: float | None = None
    amount_usd: float | None = None


class ExpenseOut(ExpenseBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
