import numpy as np

from app.documents.loader_interface import DocumentLoader


class CompositeDocumentLoader:
    """Dispatches to a PDF or image loader by file extension — composition,
    not inheritance. Extracted from the original OCRService._load_pages."""

    def __init__(self, pdf_loader: DocumentLoader, image_loader: DocumentLoader):
        self._pdf_loader = pdf_loader
        self._image_loader = image_loader

    def load_pages(self, file_path: str) -> list[np.ndarray]:
        if file_path.lower().endswith(".pdf"):
            return self._pdf_loader.load_pages(file_path)
        return self._image_loader.load_pages(file_path)
