from sqlalchemy.orm import Session

from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.product import Product


def decrement_stock_for_order(db: Session, order: Order) -> list[str]:
    warnings: list[str] = []
    items = db.query(OrderItem).filter(OrderItem.order_id == order.id).all()
    for item in items:
        if not item.sku:
            warnings.append(f"Missing SKU for order {order.order_number}")
            continue
        product = db.query(Product).filter(Product.sku == item.sku).one_or_none()
        if not product:
            warnings.append(f"SKU not found: {item.sku}")
            continue
        product.qty_on_hand = (product.qty_on_hand or 0) - (item.quantity or 0)
    order.stock_decremented = True
    db.commit()
    return warnings


def return_stock_for_order(db: Session, order: Order) -> list[str]:
    warnings: list[str] = []
    items = db.query(OrderItem).filter(OrderItem.order_id == order.id).all()
    for item in items:
        if not item.sku:
            warnings.append(f"Missing SKU for order {order.order_number}")
            continue
        product = db.query(Product).filter(Product.sku == item.sku).one_or_none()
        if not product:
            warnings.append(f"SKU not found: {item.sku}")
            continue
        product.qty_on_hand = (product.qty_on_hand or 0) + (item.quantity or 0)
    order.stock_returned = True
    db.commit()
    return warnings
