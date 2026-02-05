from __future__ import annotations

from datetime import date as dt_date

from pydantic import BaseModel


class PnLResponse(BaseModel):
    from_date: dt_date | None = None
    to_date: dt_date | None = None
    sales_pkr: float = 0
    cogs_pkr: float = 0
    shipping_gst_deduction_pkr: float = 0
    return_loss_pkr: float = 0
    expenses_total_pkr: float = 0
    expenses_by_category: dict[str, float] = {}
    ads_by_platform: dict[str, float] = {}
    net_profit_pkr: float = 0


class OrderProfitOut(BaseModel):
    order_number: str
    date: dt_date | None = None
    amount_pkr: float = 0
    cogs_pkr: float = 0
    shipping_gst_deduction_pkr: float = 0
    return_loss_pkr: float = 0
    net_profit_pkr: float = 0


class SkuProfitOut(BaseModel):
    sku: str
    qty: int = 0
    revenue_pkr: float = 0
    cogs_pkr: float = 0
    profit_pkr: float = 0
