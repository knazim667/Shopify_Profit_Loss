from datetime import datetime
from io import BytesIO

import pandas as pd
from sqlalchemy.orm import Session

from app.models.expense import Expense
from app.schemas.imports import ImportResult

FX_RATE = 280


def _parse_date(value: str | None) -> datetime | None:
    if not value:
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(value.strip(), fmt)
        except ValueError:
            continue
    return None


def _normalize_columns(df: pd.DataFrame) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for col in df.columns:
        normalized = str(col).strip().lower()
        mapping[normalized] = col
    return mapping


def import_tiktok_invoice(db: Session, content: bytes) -> ImportResult:
    result = ImportResult()
    df = pd.read_excel(BytesIO(content))
    columns = _normalize_columns(df)

    issue_col = columns.get("issue date") or columns.get("issue_date")
    amount_col = (
        columns.get("invoice amount (w/ tax)")
        or columns.get("invoice amount (w/o tax)")
        or columns.get("invoice amount")
        or columns.get("amount")
    )

    for _, row in df.iterrows():
        issue_raw = str(row.get(issue_col, "")) if issue_col else ""
        issue_date = _parse_date(issue_raw)
        amount_raw = row.get(amount_col, 0) if amount_col else 0
        try:
            amount_usd = float(amount_raw or 0)
        except (TypeError, ValueError):
            amount_usd = 0.0
        amount_pkr = amount_usd * FX_RATE

        expense = Expense(
            date=issue_date.date() if issue_date else None,
            category="Ads",
            amount_pkr=amount_pkr,
            note="TikTok invoice",
            platform="TikTok",
            fx_rate=FX_RATE,
            amount_usd=amount_usd,
        )
        db.add(expense)
        result.inserted += 1

    db.commit()
    return result
