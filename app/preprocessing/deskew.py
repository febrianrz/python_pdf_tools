import cv2
import numpy as np


def deskew(img: np.ndarray) -> np.ndarray:
    """Detect skew via Hough lines and correct it if the angle is 0.3-45 degrees.
    Extracted verbatim from the original OCRService._deskew."""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape) == 3 else img.copy()
    edges = cv2.Canny(gray, 50, 150, apertureSize=3)
    lines = cv2.HoughLinesP(
        edges,
        1,
        np.pi / 180,
        threshold=80,
        minLineLength=img.shape[1] // 5,
        maxLineGap=20,
    )
    if lines is None:
        return img

    angles = [
        np.degrees(np.arctan2(y2 - y1, x2 - x1))
        for x1, y1, x2, y2 in lines[:, 0]
        if x2 != x1
    ]
    if not angles:
        return img

    angle = float(np.median(angles))
    if abs(angle) < 0.3 or abs(angle) > 45:
        return img

    h, w = img.shape[:2]
    m = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
    return cv2.warpAffine(img, m, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
