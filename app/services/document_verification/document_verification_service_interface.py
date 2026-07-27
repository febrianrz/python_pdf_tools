from typing import Protocol

from fastapi import UploadFile

from app.services.result import Result


class DocumentVerificationServiceInterface(Protocol):
    """Contract for the document-verification use case, colocated with its
    implementation per mrsrv2 convention (no central Contracts/ folder)."""

    def verify(self, upload: UploadFile, fields: dict[str, str]) -> Result: ...
