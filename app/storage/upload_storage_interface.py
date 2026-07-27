from typing import Protocol

from fastapi import UploadFile


class UploadStorage(Protocol):
    """Contract for persisting an uploaded document to a readable path and
    cleaning it up afterward."""

    def save(self, upload: UploadFile) -> str: ...

    def cleanup(self, file_path: str) -> None: ...
