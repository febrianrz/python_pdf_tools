from fastapi import Form, HTTPException

from app.exceptions.invalid_fields_exception import InvalidFieldsException


def parse_fields(raw: str) -> dict[str, str]:
    """Parses "key:value,key2:value2" into a dict. Extracted verbatim from
    the original main.py inline parsing logic."""
    parsed: dict[str, str] = {}
    for part in raw.split(","):
        part = part.strip()
        if ":" in part:
            key, value = part.split(":", 1)
            parsed[key.strip()] = value.strip()

    if not parsed:
        raise InvalidFieldsException()

    return parsed


def parse_fields_dependency(
    fields: str = Form(..., description="Pasangan key:value dipisah koma. Contoh: nama:nukman,jabatan:manager"),
) -> dict[str, str]:
    """FastAPI dependency — the FormRequest-equivalent input-shaping boundary.
    Translates the domain-level InvalidFieldsException into the exact HTTP
    contract main.py used to raise directly."""
    try:
        return parse_fields(fields)
    except InvalidFieldsException:
        raise HTTPException(
            status_code=400,
            detail="Fields tidak valid. Gunakan format: 'nama:nukman,jabatan:manager'",
        )
