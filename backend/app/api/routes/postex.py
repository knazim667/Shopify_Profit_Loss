from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.crud.postex import (
    create_postex,
    delete_postex,
    get_postex,
    list_postex,
    update_postex,
)
from app.schemas.postex import PostexCreate, PostexOut, PostexUpdate

router = APIRouter(prefix="/postex", tags=["postex"])


@router.get("/", response_model=list[PostexOut])
def list_postex_route(
    order_ref_number: str | None = None,
    status_raw: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    limit: int = Query(default=100, le=500),
    offset: int = 0,
    db: Session = Depends(get_db),
) -> list[PostexOut]:
    return list_postex(
        db,
        order_ref_number=order_ref_number,
        status_raw=status_raw,
        date_from=date_from,
        date_to=date_to,
        limit=limit,
        offset=offset,
    )


@router.post("/", response_model=PostexOut)
def create_postex_route(payload: PostexCreate, db: Session = Depends(get_db)) -> PostexOut:
    return create_postex(db, payload)


@router.put("/{postex_id}", response_model=PostexOut)
def update_postex_route(
    postex_id: int, payload: PostexUpdate, db: Session = Depends(get_db)
) -> PostexOut:
    postex = get_postex(db, postex_id)
    if not postex:
        raise HTTPException(status_code=404, detail="PostEx transaction not found")
    return update_postex(db, postex, payload)


@router.delete("/{postex_id}")
def delete_postex_route(postex_id: int, db: Session = Depends(get_db)) -> dict:
    postex = get_postex(db, postex_id)
    if not postex:
        raise HTTPException(status_code=404, detail="PostEx transaction not found")
    delete_postex(db, postex)
    return {"status": "deleted"}
