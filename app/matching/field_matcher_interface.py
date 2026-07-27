from typing import Literal, Protocol, TypedDict


class MatchResult(TypedDict):
    input: str
    match: bool
    match_type: Literal["exact", "exact_ocr", "fuzzy", "none"]
    confidence: float


class FieldMatcher(Protocol):
    """Contract for verifying a set of expected fields against extracted text."""

    def match_all(self, extracted_text: str, fields: dict[str, str]) -> dict[str, MatchResult]: ...
