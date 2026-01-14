import re


def normalize_order_number(value: str | None) -> str:
    if not value:
        return ""
    cleaned = value.strip()
    if cleaned.startswith("#"):
        cleaned = cleaned[1:]
    cleaned = re.sub(r"\s+", "", cleaned)
    return cleaned


def normalize_phone(value: str | None) -> str | None:
    if not value:
        return None
    digits = re.sub(r"\D", "", value)
    if not digits:
        return None
    if digits.startswith("92") and len(digits) >= 12:
        digits = "0" + digits[-10:]
    elif len(digits) == 10:
        digits = "0" + digits
    return digits


def normalize_variant(value: str | None) -> str | None:
    if not value:
        return None
    raw = value.strip().lower()
    if not raw:
        return None
    raw = raw.replace("x large", "xl").replace("x-large", "xl")
    raw = raw.replace("extra large", "xl")
    raw = raw.split("/")[0].strip()
    raw = raw.split(",")[0].strip()
    size_map = {
        "s": "small",
        "small": "small",
        "m": "medium",
        "med": "medium",
        "medium": "medium",
        "l": "large",
        "large": "large",
        "xl": "xl",
        "xlarge": "xl",
        "xxl": "xxl",
    }
    return size_map.get(raw, raw)


def normalize_title_key(value: str | None) -> str | None:
    if not value:
        return None
    raw = value.strip()
    if not raw:
        return None
    raw = raw.replace("–", "-").replace("—", "-").replace("−", "-")
    raw = re.sub(r"\s*-\s*", " - ", raw)
    raw = re.sub(r"\s*\([^)]*\)", "", raw).strip()
    if " - " in raw:
        raw = raw.split(" - ", 1)[0].strip()
    raw = re.sub(r"\s+", " ", raw)
    return raw or None
