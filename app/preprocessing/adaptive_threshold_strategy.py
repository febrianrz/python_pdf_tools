import cv2
import numpy as np

from app.preprocessing.deskew import deskew


class AdaptiveThresholdStrategy:
    """Deskew + stronger CLAHE + adaptive threshold — for uneven lighting.
    Extracted verbatim from the original OCRService._layer_adaptive."""

    name = "adaptive"

    def process(self, img: np.ndarray) -> np.ndarray:
        img = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_LINEAR)
        img = deskew(img)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        gray = clahe.apply(gray)
        gray = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 10
        )
        return cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
