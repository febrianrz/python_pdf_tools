import cv2
import numpy as np

from app.exceptions.unreadable_document_exception import UnreadableDocumentException


class ImageDocumentLoader:
    """Loads a single-page raster image via OpenCV, extracted from the
    image branch of the original OCRService._load_pages."""

    def load_pages(self, file_path: str) -> list[np.ndarray]:
        img = cv2.imread(file_path)
        if img is None:
            raise UnreadableDocumentException(file_path)
        return [img]
