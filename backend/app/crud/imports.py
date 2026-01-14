from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.import_log import ImportLog
from app.schemas.imports import ImportLogCreate


def list_import_logs(db: Session, *, limit: int = 100, offset: int = 0) -> list[ImportLog]:
    stmt = select(ImportLog).order_by(ImportLog.id.desc()).limit(limit).offset(offset)
    return db.execute(stmt).scalars().all()


def create_import_log(db: Session, data: ImportLogCreate) -> ImportLog:
    log = ImportLog(**data.model_dump())
    db.add(log)
    db.commit()
    db.refresh(log)
    return log
