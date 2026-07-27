import re


class TextNormalizer:
    """Two normalization modes for field matching. Extracted verbatim from
    the original OCRService._normalize/_ocr_normalize."""

    def normalize(self, text: str) -> str:
        text = text.lower()
        text = re.sub(r"[^a-z0-9\s]", " ", text)
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    def ocr_normalize(self, text: str) -> str:
        """Canonicalizes commonly OCR-confused characters. Used for matching
        only — never for text returned to the user."""
        text = self.normalize(text)
        text = re.sub(r"[o0]", "0", text)  # o / 0  -> 0
        text = re.sub(r"[i1l]", "1", text)  # i / 1 / l -> 1
        text = re.sub(r"[s5]", "5", text)  # s / 5  -> 5
        text = re.sub(r"[b8]", "8", text)  # b / 8  -> 8
        text = re.sub(r"[g6]", "6", text)  # g / 6  -> 6
        return text
