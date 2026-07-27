import os
import shutil
import uuid

from fastapi import UploadFile

from app.config import Settings


class TempFileUploadStorage:
    """Saves an upload to `{temp_dir}/{uuid4()}{ext}` and deletes it on cleanup.

    Extracted from main.py's inline save/cleanup logic. Bug fix: drops the
    dead `processed_` cleanup branch, which referenced a file the original
    OCRService never created.
    """

    def __init__(self, settings: Settings):
        self._settings = settings
        os.makedirs(self._settings.temp_dir, exist_ok=True)

    def save(self, upload: UploadFile) -> str:
        ext = os.path.splitext(upload.filename)[1]
        file_name = f"{uuid.uuid4()}{ext}"
        file_path = os.path.join(self._settings.temp_dir, file_name)
        with open(file_path, "wb") as f:
            shutil.copyfileobj(upload.file, f)
        return file_path

    def cleanup(self, file_path: str) -> None:
        if os.path.exists(file_path):
            os.remove(file_path)
