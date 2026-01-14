from __future__ import annotations

from datetime import datetime as dt_datetime

from pydantic import BaseModel, ConfigDict


class ImportLogBase(BaseModel):
    source: str
    filename: str | None = None
    success: bool = False
    warnings: str | None = None


class ImportLogCreate(ImportLogBase):
    pass


class ImportLogOut(ImportLogBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    imported_at: dt_datetime | None = None


class ImportResult(BaseModel):
    inserted: int = 0
    updated: int = 0
    skipped: int = 0
    warnings: list[str] = []
    unmatched: list[str] = []
