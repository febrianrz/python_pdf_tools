from fastapi import UploadFile

from app.documents.loader_interface import DocumentLoader
from app.matching.field_matcher_interface import FieldMatcher
from app.preprocessing.page_extractor import PageExtractor
from app.services.base_service import BaseService
from app.services.result import Result
from app.storage.upload_storage_interface import UploadStorage


class DocumentVerificationService(BaseService):
    """Orchestrates document verification: save upload -> load pages ->
    extract text -> match fields -> cleanup. Composes its collaborators
    directly (no Repository layer — matches mrsrv2's confirmed convention
    that the Service itself is the abstraction boundary)."""

    def __init__(
        self,
        document_loader: DocumentLoader,
        page_extractor: PageExtractor,
        field_matcher: FieldMatcher,
        upload_storage: UploadStorage,
    ):
        self._document_loader = document_loader
        self._page_extractor = page_extractor
        self._field_matcher = field_matcher
        self._upload_storage = upload_storage

    def verify(self, upload: UploadFile, fields: dict[str, str]) -> Result:
        file_path = self._upload_storage.save(upload)
        try:
            return self._run_verification(file_path, fields)
        except Exception as exc:
            # Preserves the pre-refactor contract: any failure during
            # verification (unreadable file, OCR error, ...) becomes a 500
            # with the exception message, not an uncaught 500 with a generic
            # "Internal server error" envelope.
            return self.failed(str(exc))
        finally:
            self._upload_storage.cleanup(file_path)

    def _run_verification(self, file_path: str, fields: dict[str, str]) -> Result:
        pages = self._document_loader.load_pages(file_path)
        extracted_text = self._page_extractor.extract(pages)
        results = self._field_matcher.match_all(extracted_text, fields)
        data = {
            "extracted_text": extracted_text,
            "results": results,
            "overall_match": all(r["match"] for r in results.values()),
        }
        return self.ok(data=data)
