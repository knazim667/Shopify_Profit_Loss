from __future__ import annotations

from datetime import date

from pydantic import BaseModel, ConfigDict


class PostexBase(BaseModel):
    order_ref_number: str
    tracking_number: str | None = None
    status_raw: str | None = None
    cod_amount_pkr: float = 0
    shipping_charges_pkr: float = 0
    gst_pkr: float = 0
    deduction_pkr: float = 0
    net_amount_pkr: float = 0
    txn_date: date | None = None


class PostexCreate(PostexBase):
    pass


class PostexUpdate(BaseModel):
    tracking_number: str | None = None
    status_raw: str | None = None
    cod_amount_pkr: float | None = None
    shipping_charges_pkr: float | None = None
    gst_pkr: float | None = None
    deduction_pkr: float | None = None
    net_amount_pkr: float | None = None
    txn_date: date | None = None


class PostexOut(PostexBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
