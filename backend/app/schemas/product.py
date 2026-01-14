from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class ProductBase(BaseModel):
    sku: str
    title: str
    variant: str | None = ""
    qty_on_hand: int = 0
    cogs_pkr: float = 0


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    title: str | None = None
    variant: str | None = None
    qty_on_hand: int | None = None
    cogs_pkr: float | None = None


class ProductOut(ProductBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
