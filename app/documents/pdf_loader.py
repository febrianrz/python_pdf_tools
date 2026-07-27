import logging

import cv2
import fitz
import numpy as np

from app.config import Settings


class PdfDocumentLoader:
    """Renders PDF pages to BGR images via PyMuPDF, extracted from the
    original OCRService._pdf_to_images. Caps output at settings.max_pdf_pages."""

    def __init__(self, settings: Settings, logger: logging.Logger):
        self._settings = settings
        self._logger = logger

    def load_pages(self, file_path: str) -> list[np.ndarray]:
        doc = fitz.open(file_path)
        images = []
        dpi = self._settings.pdf_render_dpi
        mat = fitz.Matrix(dpi / 72, dpi / 72)
        for i, page in enumerate(doc):
            if i >= self._settings.max_pdf_pages:
                self._logger.info(
                    "[PDF] Batas %d halaman, halaman %d+ dilewati",
                    self._settings.max_pdf_pages,
                    i + 1,
                )
                break
            pix = page.get_pixmap(matrix=mat, colorspace=fitz.csRGB)
            img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3)
            images.append(cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
        doc.close()
        return images
