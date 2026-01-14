import csv
from datetime import datetime
from io import TextIOBase

from sqlalchemy.orm import Session

from app.models.order import Order
from app.models.postex_transaction import PostexTransaction
from app.schemas.imports import ImportResult
from app.services.normalization import normalize_order_number
from app.services.stock import return_stock_for_order


def _parse_date(value: str | None) -> datetime | None:
    if not value:
        return None
    for fmt in ("%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%d/%m/%Y"):
        try:
            return datetime.strptime(value.strip(), fmt)
        except ValueError:
            continue
    return None


def _to_float(value: str | None) -> float:
    try:
        return float((value or "0").strip())
    except ValueError:
        return 0.0


def _map_status(status_raw: str | None) -> str:
    if not status_raw:
        return "In Transit"
    if status_raw.strip().lower() == "delivered":
        return "Delivered"
    if status_raw.strip().lower() == "return":
        return "Return"
    return "In Transit"


def import_postex_cpr(db: Session, file_obj: TextIOBase) -> ImportResult:
    sample = file_obj.read(4096)
    file_obj.seek(0)
    reader: csv.DictReader
    try:
        dialect = csv.Sniffer().sniff(sample)
        reader = csv.DictReader(file_obj, dialect=dialect)
    except csv.Error:
        delimiter = "\t" if "\t" in sample else ","
        reader = csv.DictReader(file_obj, delimiter=delimiter)
    result = ImportResult()

    for row in reader:
        order_ref = (
            row.get("order_ref_number")
            or row.get("Order Ref")
            or row.get("ORDER_REF_NUMBER")
            or ""
        ).strip()
        tracking = (
            row.get("tracking_number")
            or row.get("Tracking No")
            or row.get("TRACKING_NUMBER")
            or ""
        ).strip() or None
        status_raw = (
            row.get("status_raw")
            or row.get("Status")
            or row.get("STATUS")
            or ""
        ).strip() or None
        cod_amount = _to_float(
            row.get("cod_amount_pkr") or row.get("COD Amount") or row.get("COD_AMOUNT")
        )
        shipping = _to_float(
            row.get("shipping_charges_pkr")
            or row.get("Shipping Charges")
            or row.get("SHIPPING_CHARGES")
        )
        gst = _to_float(row.get("gst_pkr") or row.get("GST"))
        deduction = _to_float(
            row.get("deduction_pkr") or row.get("Deduction") or row.get("DEDUCTION (4%)")
        )
        net_amount = _to_float(
            row.get("net_amount_pkr") or row.get("Net Amount") or row.get("NET_AMOUNT")
        )
        txn_date = _parse_date(row.get("txn_date") or row.get("Txn Date") or row.get("D/R Date"))

        if not order_ref:
            result.skipped += 1
            result.warnings.append("Missing order ref in PostEx row")
            continue

        txn = (
            db.query(PostexTransaction)
            .filter(
                PostexTransaction.order_ref_number == order_ref,
                PostexTransaction.tracking_number == tracking,
            )
            .one_or_none()
        )

        if txn:
            txn.status_raw = status_raw
            txn.cod_amount_pkr = cod_amount
            txn.shipping_charges_pkr = shipping
            txn.gst_pkr = gst
            txn.deduction_pkr = deduction
            txn.net_amount_pkr = net_amount
            txn.txn_date = txn_date.date() if txn_date else None
            result.updated += 1
        else:
            txn = PostexTransaction(
                order_ref_number=order_ref,
                tracking_number=tracking,
                status_raw=status_raw,
                cod_amount_pkr=cod_amount,
                shipping_charges_pkr=shipping,
                gst_pkr=gst,
                deduction_pkr=deduction,
                net_amount_pkr=net_amount,
                txn_date=txn_date.date() if txn_date else None,
            )
            db.add(txn)
            result.inserted += 1

        normalized = normalize_order_number(order_ref)
        order_number = f"#{normalized}" if normalized else order_ref
        order = db.query(Order).filter(Order.order_number == order_number).one_or_none()

        if not order:
            result.unmatched.append(order_ref)
            continue

        order.tracking_number = tracking
        order.delivery_status = _map_status(status_raw)
        if order.delivery_status == "Delivered" and cod_amount > 0:
            order.payment_status = "Received"
        else:
            order.payment_status = "Not Received"

        order.cod_amount_pkr = cod_amount
        order.shipping_charges_pkr = shipping
        order.gst_pkr = gst
        order.deduction_pkr = deduction
        order.return_loss_pkr = (
            shipping + gst + deduction if order.delivery_status == "Return" else 0
        )

        if order.delivery_status == "Return" and not order.stock_returned:
            warnings = return_stock_for_order(db, order)
            result.warnings.extend(warnings)

    db.commit()
    return result
