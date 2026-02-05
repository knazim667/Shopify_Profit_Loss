from io import TextIOWrapper

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.crud.imports import create_import_log, list_import_logs
from app.schemas.imports import ImportLogCreate, ImportLogOut, ImportResult
from app.services.import_facebook_billing import import_facebook_billing
from app.services.import_facebook_reconcile import (
    import_facebook_invoice,
    import_facebook_reconcile,
    import_facebook_statement,
)
from app.services.import_postex_cpr import import_postex_cpr
from app.services.import_shopify_orders import import_shopify_orders
from app.services.import_shopify_products import import_shopify_products
from app.services.import_tiktok_invoice import import_tiktok_invoice

router = APIRouter(prefix="/imports", tags=["imports"])

def _log_failure(db: Session, source: str, filename: str | None, error: Exception) -> None:
    create_import_log(
        db,
        ImportLogCreate(
            source=source,
            filename=filename,
            success=False,
            warnings=str(error),
        ),
    )


@router.get("/", response_model=list[ImportLogOut])
def list_imports_route(
    limit: int = Query(default=100, le=500),
    offset: int = 0,
    db: Session = Depends(get_db),
) -> list[ImportLogOut]:
    return list_import_logs(db, limit=limit, offset=offset)


@router.post("/", response_model=ImportLogOut)
def create_import_log_route(
    payload: ImportLogCreate, db: Session = Depends(get_db)
) -> ImportLogOut:
    return create_import_log(db, payload)


@router.post("/shopify-products", response_model=ImportResult)
def import_shopify_products_route(
    file: UploadFile = File(...), db: Session = Depends(get_db)
) -> ImportResult:
    try:
        with TextIOWrapper(file.file, encoding="utf-8") as wrapper:
            result = import_shopify_products(db, wrapper)
    except Exception as exc:  # pragma: no cover - surface error to client
        _log_failure(db, "shopify_products", file.filename, exc)
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    create_import_log(
        db,
        ImportLogCreate(
            source="shopify_products",
            filename=file.filename,
            success=True,
            warnings="; ".join(result.warnings) if result.warnings else None,
        ),
    )
    return result


@router.post("/shopify-orders", response_model=ImportResult)
def import_shopify_orders_route(
    file: UploadFile = File(...), db: Session = Depends(get_db)
) -> ImportResult:
    try:
        with TextIOWrapper(file.file, encoding="utf-8") as wrapper:
            result = import_shopify_orders(db, wrapper)
    except Exception as exc:  # pragma: no cover - surface error to client
        _log_failure(db, "shopify_orders", file.filename, exc)
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    create_import_log(
        db,
        ImportLogCreate(
            source="shopify_orders",
            filename=file.filename,
            success=True,
            warnings="; ".join(result.warnings) if result.warnings else None,
        ),
    )
    return result


@router.post("/postex-cpr", response_model=ImportResult)
def import_postex_route(
    file: UploadFile = File(...), db: Session = Depends(get_db)
) -> ImportResult:
    try:
        with TextIOWrapper(file.file, encoding="utf-8") as wrapper:
            result = import_postex_cpr(db, wrapper)
    except Exception as exc:  # pragma: no cover - surface error to client
        _log_failure(db, "postex_cpr", file.filename, exc)
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    create_import_log(
        db,
        ImportLogCreate(
            source="postex_cpr",
            filename=file.filename,
            success=True,
            warnings="; ".join(result.warnings) if result.warnings else None,
        ),
    )
    return result


@router.post("/tiktok-invoice", response_model=ImportResult)
def import_tiktok_route(
    file: UploadFile = File(...), db: Session = Depends(get_db)
) -> ImportResult:
    try:
        content = file.file.read()
        result = import_tiktok_invoice(db, content)
    except Exception as exc:  # pragma: no cover - surface error to client
        _log_failure(db, "tiktok_invoice", file.filename, exc)
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    create_import_log(
        db,
        ImportLogCreate(
            source="tiktok_invoice",
            filename=file.filename,
            success=True,
            warnings="; ".join(result.warnings) if result.warnings else None,
        ),
    )
    return result


@router.post("/facebook-billing", response_model=ImportResult)
def import_facebook_route(
    file: UploadFile = File(...), db: Session = Depends(get_db)
) -> ImportResult:
    try:
        with TextIOWrapper(file.file, encoding="utf-8") as wrapper:
            result = import_facebook_billing(db, wrapper)
    except Exception as exc:  # pragma: no cover - surface error to client
        _log_failure(db, "facebook_billing", file.filename, exc)
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    create_import_log(
        db,
        ImportLogCreate(
            source="facebook_billing",
            filename=file.filename,
            success=True,
            warnings="; ".join(result.warnings) if result.warnings else None,
        ),
    )
    return result


@router.post("/facebook-reconcile", response_model=ImportResult)
def import_facebook_reconcile_route(
    files: list[UploadFile] = File(...), db: Session = Depends(get_db)
) -> ImportResult:
    try:
        contents = [f.file.read() for f in files]
        result = import_facebook_reconcile(db, contents)
    except Exception as exc:  # pragma: no cover - surface error to client
        filename = ", ".join([f.filename or "" for f in files]) if files else None
        _log_failure(db, "facebook_reconcile", filename, exc)
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    create_import_log(
        db,
        ImportLogCreate(
            source="facebook_reconcile",
            filename=", ".join([f.filename or "" for f in files]) if files else None,
            success=True,
            warnings="; ".join(result.warnings) if result.warnings else None,
        ),
    )
    return result


@router.post("/facebook-statement", response_model=ImportResult)
def import_facebook_statement_route(
    file: UploadFile = File(...), db: Session = Depends(get_db)
) -> ImportResult:
    try:
        content = file.file.read()
        result = import_facebook_statement(db, content, file.filename)
    except Exception as exc:  # pragma: no cover - surface error to client
        _log_failure(db, "facebook_statement", file.filename, exc)
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    create_import_log(
        db,
        ImportLogCreate(
            source="facebook_statement",
            filename=file.filename,
            success=True,
            warnings="; ".join(result.warnings) if result.warnings else None,
        ),
    )
    return result


@router.post("/facebook-invoice", response_model=ImportResult)
def import_facebook_invoice_route(
    files: list[UploadFile] = File(...), db: Session = Depends(get_db)
) -> ImportResult:
    try:
        contents = [(f.file.read(), f.filename) for f in files]
        result = ImportResult()
        for content, filename in contents:
            partial = import_facebook_invoice(db, content, filename)
            result.inserted += partial.inserted
            result.updated += partial.updated
            result.skipped += partial.skipped
            result.warnings.extend(partial.warnings)
            result.unmatched.extend(partial.unmatched)
    except Exception as exc:  # pragma: no cover - surface error to client
        filename = ", ".join([f.filename or "" for f in files]) if files else None
        _log_failure(db, "facebook_invoice", filename, exc)
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    create_import_log(
        db,
        ImportLogCreate(
            source="facebook_invoice",
            filename=", ".join([f.filename or "" for f in files]) if files else None,
            success=True,
            warnings="; ".join(result.warnings) if result.warnings else None,
        ),
    )
    return result
