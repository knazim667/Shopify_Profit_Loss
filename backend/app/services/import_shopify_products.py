import csv
from io import TextIOBase

from sqlalchemy.orm import Session

from app.models.product import Product
from app.schemas.imports import ImportResult


PRODUCT_COLUMN_MAP = {
    "SKU": "sku",
    "Variant SKU": "sku",
    "Title": "title",
    "Variant": "variant",
    "Variant Name": "variant",
    "Variant Title": "variant",
    "Option1 Value": "option1_value",
    "Quantity": "qty_on_hand",
    "Qty On Hand": "qty_on_hand",
    "Variant Inventory Qty": "qty_on_hand",
    "Cost per item": "cogs_pkr",
    "COGS PKR": "cogs_pkr",
    "COGS": "cogs_pkr",
}


def import_shopify_products(db: Session, file_obj: TextIOBase) -> ImportResult:
    sample = file_obj.read(4096)
    file_obj.seek(0)
    reader: csv.DictReader
    try:
        dialect = csv.Sniffer().sniff(sample)
        reader = csv.DictReader(file_obj, dialect=dialect)
    except csv.Error:
        delimiter = "\t" if "\t" in sample else ","
        reader = csv.DictReader(file_obj, delimiter=delimiter)
    result = ImportResult()

    seen: dict[str, Product] = {}

    last_title_by_handle: dict[str, str] = {}

    def row_value(row: dict[str, object], field: str) -> str:
        field_key = field.strip().lower()
        for key, value in row.items():
            if key is None:
                continue
            if key.strip().lower() == field_key:
                return str(value or "")
        return ""

    for row in reader:
        mapped: dict[str, object] = {}
        for key, value in row.items():
            if key is None:
                continue
            target = PRODUCT_COLUMN_MAP.get(key.strip())
            if not target:
                continue
            mapped[target] = value

        handle = row_value(row, "Handle").strip()
        image_src = row_value(row, "Image Src").strip()
        image_position = row_value(row, "Image Position").strip()
        variant_image = row_value(row, "Variant Image").strip()

        raw_sku = mapped.get("sku")
        sku = (raw_sku or "").strip()
        if not sku:
            result.skipped += 1
            if not image_src and not image_position and not variant_image:
                result.warnings.append("Missing SKU in row")
            continue

        title = str(mapped.get("title") or "").strip()
        if not title and handle in last_title_by_handle:
            title = last_title_by_handle[handle]
        if title and handle:
            last_title_by_handle[handle] = title
        variant = str(mapped.get("variant") or "").strip()
        if not variant:
            variant = str(mapped.get("option1_value") or "").strip()

        def to_int(value: object) -> int:
            try:
                return int(float(str(value or 0).strip()))
            except ValueError:
                return 0

        def to_float(value: object) -> float | None:
            raw = str(value or "").strip()
            if not raw:
                return None
            try:
                return float(raw)
            except ValueError:
                return None

        qty_raw = str(mapped.get("qty_on_hand") or "").strip()
        qty_on_hand = to_int(qty_raw) if qty_raw else None
        cogs_pkr = to_float(mapped.get("cogs_pkr"))

        product = seen.get(sku) or db.query(Product).filter(Product.sku == sku).one_or_none()
        if product:
            if title:
                product.title = title
            if variant:
                product.variant = variant
            if qty_on_hand is not None:
                product.qty_on_hand = qty_on_hand
            if cogs_pkr is not None:
                product.cogs_pkr = cogs_pkr
            result.updated += 1
            seen[sku] = product
        else:
            product = Product(
                sku=sku,
                title=title,
                variant=variant,
                qty_on_hand=qty_on_hand or 0,
                cogs_pkr=cogs_pkr or 0,
            )
            db.add(product)
            result.inserted += 1
            seen[sku] = product

    db.commit()
    return result
