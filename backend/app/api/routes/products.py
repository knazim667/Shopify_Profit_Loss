from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.crud.products import (
    create_product,
    delete_product,
    get_product,
    list_products,
    update_product,
)
from app.schemas.product import ProductCreate, ProductOut, ProductUpdate

router = APIRouter(prefix="/products", tags=["products"])


@router.get("/", response_model=list[ProductOut])
def list_products_route(
    search: str | None = None,
    limit: int = Query(default=100, le=500),
    offset: int = 0,
    db: Session = Depends(get_db),
) -> list[ProductOut]:
    return list_products(db, search=search, limit=limit, offset=offset)


@router.post("/", response_model=ProductOut)
def create_product_route(
    payload: ProductCreate, db: Session = Depends(get_db)
) -> ProductOut:
    return create_product(db, payload)


@router.put("/{product_id}", response_model=ProductOut)
def update_product_route(
    product_id: int, payload: ProductUpdate, db: Session = Depends(get_db)
) -> ProductOut:
    product = get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return update_product(db, product, payload)


@router.delete("/{product_id}")
def delete_product_route(product_id: int, db: Session = Depends(get_db)) -> dict:
    product = get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    delete_product(db, product)
    return {"status": "deleted"}
