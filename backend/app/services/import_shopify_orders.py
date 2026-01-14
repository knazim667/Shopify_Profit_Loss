import csv
from collections import defaultdict
from datetime import datetime
from io import TextIOBase
import re

from sqlalchemy.orm import Session

from app.models.customer import Customer
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.product import Product
from app.schemas.imports import ImportResult
from app.services.normalization import (
    normalize_order_number,
    normalize_phone,
    normalize_title_key,
    normalize_variant,
)
from app.services.stock import decrement_stock_for_order

ORDER_COLUMNS = {
    "Name": "order_number",
    "Created at": "date",
    "Total": "amount_pkr",
    "Lineitem quantity": "line_quantity",
    "Lineitem sku": "sku",
    "Lineitem name": "title",
    "Lineitem variant title": "variant",
    "Billing Name": "customer_name",
    "Shipping City": "city",
    "Email": "email",
    "Phone": "phone",
}


def _parse_date(value: str | None) -> datetime | None:
    if not value:
        return None
    raw = value.strip()
    try:
        iso_candidate = raw.replace(" +0000", "+00:00")
        return datetime.fromisoformat(iso_candidate)
    except ValueError:
        pass
    for fmt in (
        "%Y-%m-%d",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d %H:%M:%S %z",
        "%Y-%m-%d %H:%M:%S %Z",
        "%m/%d/%Y %H:%M:%S",
    ):
        try:
            return datetime.strptime(raw, fmt)
        except ValueError:
            continue
    if len(raw) >= 10:
        try:
            return datetime.strptime(raw[:10], "%Y-%m-%d")
        except ValueError:
            pass
    if " +" in raw:
        trimmed = raw.split(" +", 1)[0]
        return _parse_date(trimmed)
    if " UTC" in raw:
        trimmed = raw.replace(" UTC", "")
        return _parse_date(trimmed)
    return None


def _to_int(value: str | None) -> int:
    try:
        return int(float((value or "0").strip()))
    except ValueError:
        return 0


def _to_float(value: str | None) -> float:
    try:
        return float((value or "0").strip())
    except ValueError:
        return 0.0


def import_shopify_orders(db: Session, file_obj: TextIOBase) -> ImportResult:
    sample = file_obj.read(4096)
    file_obj.seek(0)
    reader: csv.DictReader
    try:
        dialect = csv.Sniffer().sniff(sample)
        reader = csv.DictReader(file_obj, dialect=dialect)
    except csv.Error:
        delimiter = "\t" if "\t" in sample else ","
        reader = csv.DictReader(file_obj, delimiter=delimiter)

    def normalize_row(row: dict[str, str | None]) -> dict[str, str | None]:
        return {str(key).strip().lower(): value for key, value in row.items() if key is not None}

    grouped: dict[str, list[dict[str, str | None]]] = defaultdict(list)

    for row in reader:
        normalized_row = normalize_row(row)
        order_number = normalized_row.get("name") or ""
        normalized = normalize_order_number(order_number)
        if not normalized:
            continue
        grouped[normalized].append(normalized_row)

    result = ImportResult()

    for normalized, rows in grouped.items():
        first = rows[0]
        order_number = (first.get("name") or "").strip()
        if not order_number.startswith("#") or not order_number[1:].strip().isdigit():
            result.skipped += 1
            continue
        if not order_number.startswith("#"):
            order_number = f"#{order_number}"

        order = db.query(Order).filter(Order.order_number == order_number).one_or_none()
        created_at = _parse_date(first.get("created at"))
        order_date = created_at.date() if created_at else None
        amount_pkr = _to_float(first.get("total"))
        financial_status = (first.get("financial status") or "").strip()
        is_canceled = financial_status.lower() == "voided"
        customer_name = (first.get("billing name") or "").strip()
        city = (first.get("shipping city") or "").strip()
        email = (first.get("email") or "").strip() or None
        raw_phone = (
            first.get("phone")
            or first.get("billing phone")
            or first.get("shipping phone")
            or ""
        )
        phone = normalize_phone(raw_phone)

        customer = None
        if customer_name or email or phone:
            if email:
                customer = db.query(Customer).filter(Customer.email == email).one_or_none()
            if not customer and phone:
                customer = db.query(Customer).filter(Customer.phone == phone).one_or_none()
            if customer:
                if not customer.phone and phone:
                    customer.phone = phone
                if not customer.email and email:
                    customer.email = email
            else:
                customer = Customer(name=customer_name or "Unknown", email=email, phone=phone)
                db.add(customer)
                db.flush()

        if order:
            order.date = order_date
            order.amount_pkr = amount_pkr
            order.customer_id = customer.id if customer else None
            order.customer_name = customer_name or order.customer_name
            order.city = city or order.city
            order.financial_status = financial_status or order.financial_status
            order.is_canceled = is_canceled
            db.query(OrderItem).filter(OrderItem.order_id == order.id).delete()
            result.updated += 1
        else:
            order = Order(
                date=order_date,
                order_number=order_number,
                amount_pkr=amount_pkr,
                qty_total=0,
                customer_id=customer.id if customer else None,
                customer_name=customer_name or None,
                city=city or None,
                financial_status=financial_status or None,
                is_canceled=is_canceled,
            )
            db.add(order)
            db.flush()
            result.inserted += 1

        qty_total = 0
        for row in rows:
            sku = (row.get("lineitem sku") or "").strip() or None
            lineitem_name = (row.get("lineitem name") or "").strip()
            title = lineitem_name or None
            variant = (row.get("lineitem variant title") or "").strip() or None
            if lineitem_name:
                split_parts = re.split(r"\s+[–-]\s+", lineitem_name, maxsplit=1)
                if len(split_parts) == 2:
                    title_part, variant_part = split_parts
                    title = title_part.strip() or title
                    if not variant and variant_part.strip():
                        variant = variant_part.strip()
            if not sku and title:
                normalized_variant = normalize_variant(variant)
                title_key = normalize_title_key(title) or title
                candidates = db.query(Product).all()
                if title_key:
                    normalized_title_key = title_key.lower()

                    def title_matches(item: Product) -> bool:
                        item_key = normalize_title_key(item.title) or item.title
                        if not item_key:
                            return False
                        item_key = item_key.lower()
                        return item_key.startswith(normalized_title_key) or normalized_title_key in item_key

                    candidates = [item for item in candidates if title_matches(item)]
                product = None
                if normalized_variant and candidates:
                    product = next(
                        (
                            item
                            for item in candidates
                            if normalize_variant(item.variant) == normalized_variant
                            or not item.variant
                        ),
                        None,
                    )
                if not product and len(candidates) == 1:
                    product = candidates[0]
                if not product and title_key:
                    normalized_title_key = title_key.lower()
                    product = next(
                        (
                            item
                            for item in candidates
                            if (normalize_title_key(item.title) or item.title).lower()
                            == normalized_title_key
                        ),
                        None,
                    )
                if product:
                    sku = product.sku
                else:
                    result.warnings.append(f"Missing SKU for order {order_number}: {title}")
            quantity = _to_int(row.get("lineitem quantity"))
            qty_total += quantity
            line_total = 0.0
            db.add(
                OrderItem(
                    order_id=order.id,
                    sku=sku,
                    title=title,
                    variant=variant,
                    quantity=quantity,
                    line_total_pkr=line_total,
                )
            )

        order.qty_total = qty_total

        if not order.stock_decremented and not order.is_canceled:
            warnings = decrement_stock_for_order(db, order)
            result.warnings.extend(warnings)

    db.commit()
    return result
