from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.crud.expenses import (
    create_expense,
    delete_expense,
    get_expense,
    list_expenses,
    update_expense,
)
from app.schemas.expense import ExpenseCreate, ExpenseOut, ExpenseUpdate

router = APIRouter(prefix="/expenses", tags=["expenses"])


@router.get("/", response_model=list[ExpenseOut])
def list_expenses_route(
    category: str | None = None,
    platform: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    limit: int = Query(default=100, le=500),
    offset: int = 0,
    db: Session = Depends(get_db),
) -> list[ExpenseOut]:
    return list_expenses(
        db,
        category=category,
        platform=platform,
        date_from=date_from,
        date_to=date_to,
        limit=limit,
        offset=offset,
    )


@router.post("/", response_model=ExpenseOut)
def create_expense_route(
    payload: ExpenseCreate, db: Session = Depends(get_db)
) -> ExpenseOut:
    return create_expense(db, payload)


@router.put("/{expense_id}", response_model=ExpenseOut)
def update_expense_route(
    expense_id: int, payload: ExpenseUpdate, db: Session = Depends(get_db)
) -> ExpenseOut:
    expense = get_expense(db, expense_id)
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    return update_expense(db, expense, payload)


@router.delete("/{expense_id}")
def delete_expense_route(expense_id: int, db: Session = Depends(get_db)) -> dict:
    expense = get_expense(db, expense_id)
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    delete_expense(db, expense)
    return {"status": "deleted"}
