from __future__ import annotations

from datetime import date as dt_date

from pydantic import BaseModel, ConfigDict


class OrderItemBase(BaseModel):
    sku: str | None = None
    title: str | None = None
    variant: str | None = None
    quantity: int = 0
    line_total_pkr: float = 0


class OrderItemCreate(OrderItemBase):
    pass


class OrderItemOut(OrderItemBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    order_id: int


class OrderBase(BaseModel):
    date: dt_date | None = None
    order_number: str
    amount_pkr: float = 0
    qty_total: int = 0
    customer_id: int | None = None
    customer_name: str | None = None
    city: str | None = None
    tracking_number: str | None = None
    delivery_status: str | None = None
    payment_status: str | None = None
    financial_status: str | None = None
    is_canceled: bool = False
    cod_amount_pkr: float = 0
    shipping_charges_pkr: float = 0
    gst_pkr: float = 0
    deduction_pkr: float = 0
    return_loss_pkr: float = 0
    stock_decremented: bool = False
    stock_returned: bool = False


class OrderCreate(OrderBase):
    items: list[OrderItemCreate] = []


class OrderUpdate(BaseModel):
    date: dt_date | None = None
    amount_pkr: float | None = None
    qty_total: int | None = None
    customer_id: int | None = None
    customer_name: str | None = None
    city: str | None = None
    tracking_number: str | None = None
    delivery_status: str | None = None
    payment_status: str | None = None
    financial_status: str | None = None
    is_canceled: bool | None = None
    cod_amount_pkr: float | None = None
    shipping_charges_pkr: float | None = None
    gst_pkr: float | None = None
    deduction_pkr: float | None = None
    return_loss_pkr: float | None = None
    stock_decremented: bool | None = None
    stock_returned: bool | None = None
    items: list[OrderItemCreate] | None = None


class OrderOut(OrderBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    items: list[OrderItemOut] = []
