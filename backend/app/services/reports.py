from __future__ import annotations

from collections import defaultdict
from datetime import date as dt_date

from sqlalchemy.orm import Session, selectinload

from app.models.expense import Expense
from app.models.order import Order
from app.models.product import Product
from app.schemas.reports import OrderProfitOut, PnLResponse, SkuProfitOut


def _order_query(db: Session, date_from: dt_date | None, date_to: dt_date | None):
    query = db.query(Order).options(selectinload(Order.items))
    if date_from:
        query = query.filter(Order.date >= date_from)
    if date_to:
        query = query.filter(Order.date <= date_to)
    return query


def _expense_query(db: Session, date_from: dt_date | None, date_to: dt_date | None):
    query = db.query(Expense)
    if date_from:
        query = query.filter(Expense.date >= date_from)
    if date_to:
        query = query.filter(Expense.date <= date_to)
    return query


def _product_cogs_map(db: Session) -> dict[str, float]:
    rows = db.query(Product.sku, Product.cogs_pkr).all()
    return {sku: float(cogs or 0) for sku, cogs in rows}

def _round(value: float) -> float:
    return round(value, 2)

def _is_return(order: Order) -> bool:
    return (order.delivery_status or "").strip().lower() == "return"

def _is_delivered(order: Order) -> bool:
    return (order.delivery_status or "").strip().lower() == "delivered"

def _is_canceled(order: Order) -> bool:
    if getattr(order, "is_canceled", False):
        return True
    status = (order.financial_status or "").strip().lower()
    return status == "voided"

def _is_reportable(order: Order) -> bool:
    return _is_delivered(order) or _is_return(order)

def _order_revenue(order: Order) -> float:
    if _is_return(order):
        return 0.0
    return float(order.amount_pkr or 0)


def get_pnl_report(db: Session, date_from: dt_date | None, date_to: dt_date | None) -> PnLResponse:
    orders = _order_query(db, date_from, date_to).all()
    cogs_map = _product_cogs_map(db)

    sales = 0.0
    cogs_total = 0.0
    shipping_gst_deduction = 0.0
    return_loss = 0.0

    for order in orders:
        if not _is_reportable(order):
            continue
        if _is_canceled(order) and not _is_return(order):
            continue
        sales += _order_revenue(order)
        if _is_return(order):
            return_loss += float(order.return_loss_pkr or 0)
        else:
            shipping_gst_deduction += float(order.shipping_charges_pkr or 0)
            shipping_gst_deduction += float(order.gst_pkr or 0)
            shipping_gst_deduction += float(order.deduction_pkr or 0)
            return_loss += float(order.return_loss_pkr or 0)
        if not _is_return(order):
            for item in order.items:
                if not item.sku:
                    continue
                cogs_total += (item.quantity or 0) * cogs_map.get(item.sku, 0.0)

    expenses = _expense_query(db, date_from, date_to).all()
    expenses_by_category: dict[str, float] = defaultdict(float)
    ads_by_platform: dict[str, float] = defaultdict(float)
    expenses_total = 0.0
    for expense in expenses:
        amount = float(expense.amount_pkr or 0)
        expenses_total += amount
        category = expense.category or "Uncategorized"
        expenses_by_category[category] += amount
        if category == "Ads":
            platform = expense.platform or "Other"
            ads_by_platform[platform] += amount

    net_profit = sales - cogs_total - shipping_gst_deduction - return_loss - expenses_total

    return PnLResponse(
        from_date=date_from,
        to_date=date_to,
        sales_pkr=_round(sales),
        cogs_pkr=_round(cogs_total),
        shipping_gst_deduction_pkr=_round(shipping_gst_deduction),
        return_loss_pkr=_round(return_loss),
        expenses_total_pkr=_round(expenses_total),
        expenses_by_category={k: _round(v) for k, v in expenses_by_category.items()},
        ads_by_platform={k: _round(v) for k, v in ads_by_platform.items()},
        net_profit_pkr=_round(net_profit),
    )


def get_profit_per_order(
    db: Session, date_from: dt_date | None, date_to: dt_date | None
) -> list[OrderProfitOut]:
    orders = _order_query(db, date_from, date_to).all()
    cogs_map = _product_cogs_map(db)
    results: list[OrderProfitOut] = []

    for order in orders:
        if not _is_reportable(order):
            continue
        if _is_canceled(order) and not _is_return(order):
            continue
        cogs_total = 0.0
        if not _is_return(order):
            for item in order.items:
                if not item.sku:
                    continue
                cogs_total += (item.quantity or 0) * cogs_map.get(item.sku, 0.0)

        if _is_return(order):
            shipping_gst_deduction = 0.0
        else:
            shipping_gst_deduction = (
                float(order.shipping_charges_pkr or 0)
                + float(order.gst_pkr or 0)
                + float(order.deduction_pkr or 0)
            )
        return_loss = float(order.return_loss_pkr or 0)
        amount = _order_revenue(order)
        net_profit = amount - cogs_total - shipping_gst_deduction - return_loss

        results.append(
            OrderProfitOut(
                order_number=order.order_number,
                date=order.date,
                amount_pkr=_round(amount),
                cogs_pkr=_round(cogs_total),
                shipping_gst_deduction_pkr=_round(shipping_gst_deduction),
                return_loss_pkr=_round(return_loss),
                net_profit_pkr=_round(net_profit),
            )
        )

    return results


def get_profit_per_sku(
    db: Session, date_from: dt_date | None, date_to: dt_date | None
) -> list[SkuProfitOut]:
    orders = _order_query(db, date_from, date_to).all()
    cogs_map = _product_cogs_map(db)

    aggregates: dict[str, SkuProfitOut] = {}

    for order in orders:
        if not _is_reportable(order):
            continue
        if _is_canceled(order):
            continue
        if _is_return(order):
            continue
        order_amount = _order_revenue(order)
        qty_total = order.qty_total or 0
        for item in order.items:
            if not item.sku:
                continue
            unit_revenue = order_amount / qty_total if qty_total else 0
            revenue = unit_revenue * (item.quantity or 0)
            cogs = (item.quantity or 0) * cogs_map.get(item.sku, 0.0)

            if item.sku not in aggregates:
                aggregates[item.sku] = SkuProfitOut(sku=item.sku)

            entry = aggregates[item.sku]
            entry.qty += item.quantity or 0
            entry.revenue_pkr = _round(entry.revenue_pkr + revenue)
            entry.cogs_pkr = _round(entry.cogs_pkr + cogs)
            entry.profit_pkr = _round(entry.revenue_pkr - entry.cogs_pkr)

    return list(aggregates.values())
