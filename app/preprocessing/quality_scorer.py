import re


class QualityScorer:
    """Scores OCR output text quality — clean-character ratio + word-count
    bonus. Extracted verbatim from the original OCRService._quality_score."""

    def score(self, text: str) -> float:
        if not text.strip():
            return 0.0
        clean_ratio = len(re.findall(r"[a-zA-Z0-9\s]", text)) / len(text)
        word_bonus = min(1.0, len(text.split()) / 20)
        return clean_ratio * 0.7 + word_bonus * 0.3
