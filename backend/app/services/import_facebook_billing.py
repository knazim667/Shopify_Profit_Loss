import csv
from datetime import datetime
from io import StringIO, TextIOBase

from sqlalchemy.orm import Session

from app.models.expense import Expense
from app.schemas.imports import ImportResult


def _parse_date(value: str | None) -> datetime | None:
    if not value:
        return None
    for fmt in ("%m/%d/%Y", "%m/%d/%y", "%Y-%m-%d"):
        try:
            return datetime.strptime(value.strip(), fmt)
        except ValueError:
            continue
    return None


def _to_float(value: str | None) -> float:
    if value is None:
        return 0.0
    cleaned = str(value).replace(",", "").strip()
    try:
        return float(cleaned or 0)
    except ValueError:
        return 0.0


def _extract_table(text: str) -> StringIO:
    lines = [line for line in text.splitlines() if line.strip()]
    header_index = -1
    for idx, line in enumerate(lines):
        normalized = line.strip().lower()
        if "date" in normalized and "amount" in normalized and "currency" in normalized:
            header_index = idx
            break
    if header_index == -1:
        return StringIO("")
    return StringIO("\n".join(lines[header_index:]))


def import_facebook_billing(db: Session, file_obj: TextIOBase) -> ImportResult:
    result = ImportResult()
    content = file_obj.read()
    if not content:
        result.warnings.append("Empty file")
        return result

    table_io = _extract_table(content)
    sample = table_io.read(4096)
    table_io.seek(0)

    reader: csv.DictReader
    try:
        dialect = csv.Sniffer().sniff(sample)
        reader = csv.DictReader(table_io, dialect=dialect)
    except csv.Error:
        delimiter = "\t" if "\t" in sample else ","
        reader = csv.DictReader(table_io, delimiter=delimiter)

    for row in reader:
        date_raw = row.get("Date") or row.get("date") or ""
        amount_raw = row.get("Amount") or row.get("amount") or ""
        currency = (row.get("Currency") or row.get("currency") or "").strip().upper()
        if not date_raw or not amount_raw:
            result.skipped += 1
            continue
        if currency and currency != "PKR":
            result.warnings.append(f"Non-PKR currency {currency} found")
        amount_pkr = _to_float(amount_raw)
        expense = Expense(
            date=_parse_date(date_raw).date() if _parse_date(date_raw) else None,
            category="Ads",
            amount_pkr=amount_pkr,
            invoice_amount_pkr=amount_pkr,
            note="Facebook billing (CSV)",
            platform="Facebook",
        )
        db.add(expense)
        result.inserted += 1

    db.commit()
    return result
