import cv2
import numpy as np

from app.preprocessing.deskew import deskew


class DeskewStrategy:
    """Like FastStrategy, plus skew correction.
    Extracted verbatim from the original OCRService._layer_deskew."""

    name = "deskew"

    def process(self, img: np.ndarray) -> np.ndarray:
        img = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_LINEAR)
        img = deskew(img)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        return cv2.cvtColor(clahe.apply(gray), cv2.COLOR_GRAY2BGR)
