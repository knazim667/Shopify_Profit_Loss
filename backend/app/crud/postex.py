from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.postex_transaction import PostexTransaction
from app.schemas.postex import PostexCreate, PostexUpdate


def list_postex(
    db: Session,
    *,
    order_ref_number: str | None = None,
    status_raw: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    limit: int = 100,
    offset: int = 0,
) -> list[PostexTransaction]:
    stmt = select(PostexTransaction)
    if order_ref_number:
        stmt = stmt.where(PostexTransaction.order_ref_number.ilike(f"%{order_ref_number}%"))
    if status_raw:
        stmt = stmt.where(PostexTransaction.status_raw == status_raw)
    if date_from:
        stmt = stmt.where(PostexTransaction.txn_date >= date_from)
    if date_to:
        stmt = stmt.where(PostexTransaction.txn_date <= date_to)
    stmt = stmt.order_by(PostexTransaction.id.desc()).limit(limit).offset(offset)
    return db.execute(stmt).scalars().all()


def get_postex(db: Session, postex_id: int) -> PostexTransaction | None:
    return db.get(PostexTransaction, postex_id)


def create_postex(db: Session, data: PostexCreate) -> PostexTransaction:
    postex = PostexTransaction(**data.model_dump())
    db.add(postex)
    db.commit()
    db.refresh(postex)
    return postex


def update_postex(db: Session, postex: PostexTransaction, data: PostexUpdate) -> PostexTransaction:
    updates = data.model_dump(exclude_unset=True)
    for key, value in updates.items():
        setattr(postex, key, value)
    db.commit()
    db.refresh(postex)
    return postex


def delete_postex(db: Session, postex: PostexTransaction) -> None:
    db.delete(postex)
    db.commit()
