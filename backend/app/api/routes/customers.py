from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.crud.customers import (
    create_customer,
    delete_customer,
    get_customer,
    list_customers,
    update_customer,
)
from app.schemas.customer import CustomerCreate, CustomerOut, CustomerUpdate

router = APIRouter(prefix="/customers", tags=["customers"])


@router.get("/", response_model=list[CustomerOut])
def list_customers_route(
    search: str | None = None,
    limit: int = Query(default=100, le=500),
    offset: int = 0,
    db: Session = Depends(get_db),
) -> list[CustomerOut]:
    return list_customers(db, search=search, limit=limit, offset=offset)


@router.post("/", response_model=CustomerOut)
def create_customer_route(
    payload: CustomerCreate, db: Session = Depends(get_db)
) -> CustomerOut:
    return create_customer(db, payload)


@router.put("/{customer_id}", response_model=CustomerOut)
def update_customer_route(
    customer_id: int, payload: CustomerUpdate, db: Session = Depends(get_db)
) -> CustomerOut:
    customer = get_customer(db, customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return update_customer(db, customer, payload)


@router.delete("/{customer_id}")
def delete_customer_route(customer_id: int, db: Session = Depends(get_db)) -> dict:
    customer = get_customer(db, customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    delete_customer(db, customer)
    return {"status": "deleted"}
