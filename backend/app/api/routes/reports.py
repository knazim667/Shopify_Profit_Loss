from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.schemas.reports import OrderProfitOut, PnLResponse, SkuProfitOut
from app.services.reports import get_pnl_report, get_profit_per_order, get_profit_per_sku

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/pnl", response_model=PnLResponse)
def pnl_report(
    date_from: date | None = None,
    date_to: date | None = None,
    db: Session = Depends(get_db),
) -> PnLResponse:
    return get_pnl_report(db, date_from, date_to)


@router.get("/orders-profit", response_model=list[OrderProfitOut])
def orders_profit_report(
    date_from: date | None = None,
    date_to: date | None = None,
    db: Session = Depends(get_db),
) -> list[OrderProfitOut]:
    return get_profit_per_order(db, date_from, date_to)


@router.get("/sku-profit", response_model=list[SkuProfitOut])
def sku_profit_report(
    date_from: date | None = None,
    date_to: date | None = None,
    db: Session = Depends(get_db),
) -> list[SkuProfitOut]:
    return get_profit_per_sku(db, date_from, date_to)
