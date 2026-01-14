from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.order import Order
from app.models.order_item import OrderItem
from app.schemas.order import OrderCreate, OrderUpdate


def list_orders(
    db: Session,
    *,
    order_number: str | None = None,
    delivery_status: str | None = None,
    payment_status: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    limit: int = 100,
    offset: int = 0,
) -> list[Order]:
    stmt = select(Order)
    if order_number:
        stmt = stmt.where(Order.order_number.ilike(f"%{order_number}%"))
    if delivery_status:
        stmt = stmt.where(Order.delivery_status == delivery_status)
    if payment_status:
        stmt = stmt.where(Order.payment_status == payment_status)
    if date_from:
        stmt = stmt.where(Order.date >= date_from)
    if date_to:
        stmt = stmt.where(Order.date <= date_to)
    stmt = stmt.order_by(Order.id.desc()).limit(limit).offset(offset)
    return db.execute(stmt).scalars().all()


def get_order(db: Session, order_id: int) -> Order | None:
    return db.get(Order, order_id)


def create_order(db: Session, data: OrderCreate) -> Order:
    order_data = data.model_dump(exclude={"items"})
    order = Order(**order_data)
    db.add(order)
    db.flush()
    for item in data.items:
        db.add(OrderItem(order_id=order.id, **item.model_dump()))
    db.commit()
    db.refresh(order)
    return order


def update_order(db: Session, order: Order, data: OrderUpdate) -> Order:
    updates = data.model_dump(exclude_unset=True, exclude={"items"})
    for key, value in updates.items():
        setattr(order, key, value)

    if data.items is not None:
        db.query(OrderItem).filter(OrderItem.order_id == order.id).delete()
        for item in data.items:
            db.add(OrderItem(order_id=order.id, **item.model_dump()))

    db.commit()
    db.refresh(order)
    return order


def delete_order(db: Session, order: Order) -> None:
    db.delete(order)
    db.commit()
