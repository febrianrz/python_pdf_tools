from typing import Literal

from pydantic import BaseModel


class FieldMatchResult(BaseModel):
    input: str
    match: bool
    match_type: Literal["exact", "exact_ocr", "fuzzy", "none"]
    confidence: float


class VerifyDocumentData(BaseModel):
    extracted_text: str
    results: dict[str, FieldMatchResult]
    overall_match: bool


class VerifyDocumentResponse(BaseModel):
    """Documents the response shape for OpenAPI. The controller still
    hand-builds the actual JSON to guarantee byte-for-byte wire parity with
    the pre-refactor contract; this model is not used to reshape output."""

    success: bool
    data: VerifyDocumentData
