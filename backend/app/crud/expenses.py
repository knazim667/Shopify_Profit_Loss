from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.expense import Expense
from app.schemas.expense import ExpenseCreate, ExpenseUpdate

DEFAULT_FX_RATE = 280.0


def _apply_fx(expense: Expense) -> None:
    if expense.amount_pkr and expense.amount_pkr > 0:
        return
    if expense.amount_usd is None:
        return
    if expense.fx_rate is None:
        expense.fx_rate = DEFAULT_FX_RATE
    expense.amount_pkr = float(expense.amount_usd or 0) * float(expense.fx_rate or 0)


def list_expenses(
    db: Session,
    *,
    category: str | None = None,
    platform: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    limit: int = 100,
    offset: int = 0,
) -> list[Expense]:
    stmt = select(Expense)
    if category:
        stmt = stmt.where(Expense.category == category)
    if platform:
        stmt = stmt.where(Expense.platform == platform)
    if date_from:
        stmt = stmt.where(Expense.date >= date_from)
    if date_to:
        stmt = stmt.where(Expense.date <= date_to)
    stmt = stmt.order_by(Expense.id.desc()).limit(limit).offset(offset)
    return db.execute(stmt).scalars().all()


def get_expense(db: Session, expense_id: int) -> Expense | None:
    return db.get(Expense, expense_id)


def create_expense(db: Session, data: ExpenseCreate) -> Expense:
    expense = Expense(**data.model_dump())
    _apply_fx(expense)
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


def update_expense(db: Session, expense: Expense, data: ExpenseUpdate) -> Expense:
    updates = data.model_dump(exclude_unset=True)
    for key, value in updates.items():
        setattr(expense, key, value)
    _apply_fx(expense)
    db.commit()
    db.refresh(expense)
    return expense


def delete_expense(db: Session, expense: Expense) -> None:
    db.delete(expense)
    db.commit()
