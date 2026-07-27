import cv2
import numpy as np

from app.preprocessing.deskew import deskew


class AggressiveStrategy:
    """Deskew + bilateral filter + CLAHE + Otsu + morphological opening —
    for heavy-noise documents. Extracted verbatim from the original
    OCRService._layer_aggressive."""

    name = "aggressive"

    def process(self, img: np.ndarray) -> np.ndarray:
        img = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_LINEAR)
        img = deskew(img)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        gray = cv2.bilateralFilter(gray, d=7, sigmaColor=75, sigmaSpace=75)
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        gray = clahe.apply(gray)
        _, gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        kernel = np.ones((2, 2), np.uint8)
        gray = cv2.morphologyEx(gray, cv2.MORPH_OPEN, kernel)
        return cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
