from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class CustomerBase(BaseModel):
    name: str
    email: str | None = None
    phone: str | None = None


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None


class CustomerOut(CustomerBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
