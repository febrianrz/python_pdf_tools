from typing import Protocol


class PdfServiceInterface(Protocol):
    """Contract for PDF manipulation with PyMuPDF, colocated with its
    implementation per this project's convention (no central Contracts/ folder)."""

    def add_footnote(self, pdf_bytes: bytes, note: str, position: str, align: str) -> tuple[bytes, list[dict]]: ...

    def page_info(self, pdf_bytes: bytes) -> dict: ...
