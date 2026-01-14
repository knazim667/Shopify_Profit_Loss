from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.crud.orders import (
    create_order,
    delete_order,
    get_order,
    list_orders,
    update_order,
)
from app.schemas.order import OrderCreate, OrderOut, OrderUpdate

router = APIRouter(prefix="/orders", tags=["orders"])


@router.get("/", response_model=list[OrderOut])
def list_orders_route(
    order_number: str | None = None,
    delivery_status: str | None = None,
    payment_status: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    limit: int = Query(default=100, le=500),
    offset: int = 0,
    db: Session = Depends(get_db),
) -> list[OrderOut]:
    return list_orders(
        db,
        order_number=order_number,
        delivery_status=delivery_status,
        payment_status=payment_status,
        date_from=date_from,
        date_to=date_to,
        limit=limit,
        offset=offset,
    )


@router.post("/", response_model=OrderOut)
def create_order_route(payload: OrderCreate, db: Session = Depends(get_db)) -> OrderOut:
    return create_order(db, payload)


@router.put("/{order_id}", response_model=OrderOut)
def update_order_route(
    order_id: int, payload: OrderUpdate, db: Session = Depends(get_db)
) -> OrderOut:
    order = get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return update_order(db, order, payload)


@router.delete("/{order_id}")
def delete_order_route(order_id: int, db: Session = Depends(get_db)) -> dict:
    order = get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    delete_order(db, order)
    return {"status": "deleted"}
