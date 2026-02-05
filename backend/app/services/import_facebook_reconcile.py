from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date as dt_date, datetime
from io import BytesIO
from typing import Iterable

from pypdf import PdfReader
from sqlalchemy.orm import Session

from app.models.expense import Expense
from app.models.facebook_statement_txn import FacebookStatementTxn
from app.schemas.imports import ImportResult


@dataclass
class FacebookInvoice:
    reference_id: str
    invoice_amount_pkr: float
    invoice_date: dt_date | None
    transaction_id: str | None = None


@dataclass
class StatementTxn:
    reference_id: str
    amount_pkr: float
    txn_date: dt_date | None


_MONTHS = (
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "May",
    "Jun",
    "Jul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
)


def _extract_text(content: bytes) -> str:
    reader = PdfReader(BytesIO(content))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def _parse_date(text: str | None) -> dt_date | None:
    if not text:
        return None
    try:
        return datetime.strptime(text.strip(), "%b %d, %Y").date()
    except ValueError:
        return None


def _parse_amount(value: str | None) -> float | None:
    if not value:
        return None
    cleaned = value.replace(",", "").replace("PKR", "").replace(" ", "")
    try:
        return float(cleaned)
    except ValueError:
        return None


def _is_statement(text: str) -> bool:
    return "Account Statement" in text and "Account transactions" in text


def _is_invoice(text: str) -> bool:
    return "Reference Number:" in text and "Invoice/Payment Date" in text


def _extract_invoice(text: str) -> FacebookInvoice | None:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    reference_id = None
    transaction_id = None
    invoice_date = None
    invoice_amount = None

    for line in lines:
        if "Reference Number:" in line:
            match = re.search(r"Reference Number:\s*([A-Z0-9]+)", line)
            if match:
                reference_id = match.group(1)
        if "Transaction ID" in line:
            match = re.search(r"Transaction ID\\s*([0-9\\-]+)", line)
            if match:
                transaction_id = match.group(1)

    date_match = re.search(
        rf"({'|'.join(_MONTHS)})\s+\d{{1,2}},\s+\d{{4}}",
        text,
    )
    invoice_date = _parse_date(date_match.group(0)) if date_match else None

    if reference_id:
        for idx, line in enumerate(lines):
            if reference_id in line:
                for offset in range(0, 12):
                    if idx + offset >= len(lines):
                        break
                    amount_match = re.search(r"PKR\s*([0-9,]+(?:\.\d{2})?)", lines[idx + offset])
                    if amount_match:
                        invoice_amount = _parse_amount(amount_match.group(1))
                        break
                if invoice_amount is not None:
                    break

    if invoice_amount is None:
        amount_match = re.search(r"PKR\s*([0-9,]+(?:\.\d{2})?)", text)
        if amount_match:
            invoice_amount = _parse_amount(amount_match.group(1))

    if not reference_id or invoice_amount is None:
        return None

    return FacebookInvoice(
        reference_id=reference_id,
        invoice_amount_pkr=invoice_amount,
        invoice_date=invoice_date,
        transaction_id=transaction_id,
    )


def _extract_statement(text: str) -> list[StatementTxn]:
    lines = [line.strip() for line in text.splitlines()]
    transactions: list[StatementTxn] = []
    current_date: dt_date | None = None

    for i, line in enumerate(lines):
        date_match = re.search(r"\d{1,2} \w{3}, 20\d{2}", line)
        if date_match:
            current_date = datetime.strptime(date_match.group(0), "%d %b, %Y").date()

        if "PUR/FACEBK" not in line:
            continue

        desc_lines = [line]
        amount_text = None

        amount_match = re.search(r"([+-]\s*[0-9,]+(?:\.\d{2})?)\s*$", line)
        if amount_match:
            amount_text = amount_match.group(1)
        else:
            for offset in range(1, 6):
                if i + offset >= len(lines):
                    break
                next_line = lines[i + offset].strip()
                if re.match(r"^[+-]\s*[0-9,]+(?:\.\d{2})?$", next_line):
                    amount_text = next_line
                    break
                if re.search(r"\d{1,2} \w{3}, 20\d{2}", next_line):
                    break
                desc_lines.append(next_line)

        description = " ".join([d for d in desc_lines if d])
        ref_match = re.search(r"\*([A-Z0-9]+)", description)
        if not ref_match or not amount_text:
            continue
        amount = _parse_amount(amount_text.replace("+", "").replace("-", ""))
        if amount is None:
            continue

        transactions.append(
            StatementTxn(
                reference_id=ref_match.group(1),
                amount_pkr=amount,
                txn_date=current_date,
            )
        )

    return transactions


def _pick_best_match(invoice: FacebookInvoice, candidates: list[StatementTxn]) -> StatementTxn | None:
    if not candidates:
        return None
    if invoice.invoice_date is None:
        return candidates[0]

    def score(txn: StatementTxn) -> tuple[int, float]:
        day_diff = abs((txn.txn_date - invoice.invoice_date).days) if txn.txn_date else 999
        amount_diff = abs((txn.amount_pkr or 0) - (invoice.invoice_amount_pkr or 0))
        return (day_diff, amount_diff)

    return sorted(candidates, key=score)[0]


def import_facebook_reconcile(db: Session, files: Iterable[bytes]) -> ImportResult:
    result = ImportResult()
    statement_text = None
    invoice_texts: list[str] = []

    for content in files:
        if not content:
            continue
        text = _extract_text(content)
        if _is_statement(text):
            if statement_text is not None:
                result.warnings.append("Multiple statements detected; using the first one.")
            else:
                statement_text = text
        elif _is_invoice(text):
            invoice_texts.append(text)
        else:
            result.warnings.append("Unrecognized PDF skipped.")

    if not statement_text:
        result.warnings.append("No bank statement PDF detected.")
        return result

    statements = _extract_statement(statement_text)
    if not statements:
        result.warnings.append("No Facebook transactions found in statement.")
        return result

    bank_by_ref: dict[str, list[StatementTxn]] = {}
    for txn in statements:
        bank_by_ref.setdefault(txn.reference_id, []).append(txn)

    _store_statement_txns(db, statements, source_filename=None)

    for text in invoice_texts:
        invoice = _extract_invoice(text)
        if not invoice:
            result.skipped += 1
            result.warnings.append("Invoice missing reference or amount.")
            continue

        matches = bank_by_ref.get(invoice.reference_id, [])
        match = _pick_best_match(invoice, matches)

        bank_amount = match.amount_pkr if match else None
        adjustment = None
        if bank_amount is not None:
            adjustment = bank_amount - invoice.invoice_amount_pkr

        expense = Expense(
            date=invoice.invoice_date,
            category="Ads",
            amount_pkr=invoice.invoice_amount_pkr,
            invoice_amount_pkr=invoice.invoice_amount_pkr,
            bank_amount_pkr=bank_amount,
            adjustment_pkr=adjustment,
            note="Facebook invoice (PDF)",
            platform="Facebook",
            reference_id=invoice.reference_id,
        )
        db.add(expense)
        result.inserted += 1

        if match:
            matches.remove(match)
        else:
            result.unmatched.append(invoice.reference_id)

    db.commit()
    return result


def _store_statement_txns(
    db: Session, statements: list[StatementTxn], source_filename: str | None
) -> None:
    for txn in statements:
        exists = (
            db.query(FacebookStatementTxn)
            .filter(
                FacebookStatementTxn.reference_id == txn.reference_id,
                FacebookStatementTxn.amount_pkr == txn.amount_pkr,
                FacebookStatementTxn.txn_date == txn.txn_date,
            )
            .first()
        )
        if exists:
            continue
        db.add(
            FacebookStatementTxn(
                reference_id=txn.reference_id,
                amount_pkr=txn.amount_pkr,
                txn_date=txn.txn_date,
                description=None,
                source_filename=source_filename,
            )
        )


def import_facebook_statement(
    db: Session, content: bytes, filename: str | None = None
) -> ImportResult:
    result = ImportResult()
    if not content:
        result.warnings.append("Empty file")
        return result
    text = _extract_text(content)
    if not _is_statement(text):
        result.warnings.append("Not a statement PDF")
        return result
    statements = _extract_statement(text)
    for txn in statements:
        exists = (
            db.query(FacebookStatementTxn)
            .filter(
                FacebookStatementTxn.reference_id == txn.reference_id,
                FacebookStatementTxn.amount_pkr == txn.amount_pkr,
                FacebookStatementTxn.txn_date == txn.txn_date,
            )
            .first()
        )
        if exists:
            result.skipped += 1
            continue
        db.add(
            FacebookStatementTxn(
                reference_id=txn.reference_id,
                amount_pkr=txn.amount_pkr,
                txn_date=txn.txn_date,
                description=None,
                source_filename=filename,
            )
        )
        result.inserted += 1
    db.commit()
    return result


def import_facebook_invoice(
    db: Session, content: bytes, filename: str | None = None
) -> ImportResult:
    result = ImportResult()
    if not content:
        result.warnings.append("Empty file")
        return result
    text = _extract_text(content)
    if not _is_invoice(text):
        result.warnings.append("Not an invoice PDF")
        return result
    invoice = _extract_invoice(text)
    if not invoice:
        result.warnings.append("Invoice missing reference or amount.")
        result.skipped += 1
        return result

    statement_matches = (
        db.query(FacebookStatementTxn)
        .filter(
            FacebookStatementTxn.reference_id == invoice.reference_id,
            FacebookStatementTxn.matched_expense_id.is_(None),
        )
        .all()
    )
    match = None
    if statement_matches:
        match = _pick_best_match(
            invoice,
            [
                StatementTxn(
                    reference_id=txn.reference_id,
                    amount_pkr=float(txn.amount_pkr or 0),
                    txn_date=txn.txn_date,
                )
                for txn in statement_matches
            ],
        )

    bank_amount = match.amount_pkr if match else None
    adjustment = None
    if bank_amount is not None:
        adjustment = bank_amount - invoice.invoice_amount_pkr

    expense = Expense(
        date=invoice.invoice_date,
        category="Ads",
        amount_pkr=invoice.invoice_amount_pkr,
        invoice_amount_pkr=invoice.invoice_amount_pkr,
        bank_amount_pkr=bank_amount,
        adjustment_pkr=adjustment,
        note="Facebook invoice (PDF)",
        platform="Facebook",
        reference_id=invoice.reference_id,
    )
    db.add(expense)
    db.flush()

    if match:
        for txn in statement_matches:
            if (
                txn.reference_id == match.reference_id
                and float(txn.amount_pkr or 0) == match.amount_pkr
                and txn.txn_date == match.txn_date
                and txn.matched_expense_id is None
            ):
                txn.matched_expense_id = expense.id
                break
    else:
        result.unmatched.append(invoice.reference_id)

    db.commit()
    result.inserted += 1
    return result
