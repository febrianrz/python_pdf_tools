from difflib import SequenceMatcher

from app.config import Settings
from app.matching.field_matcher_interface import MatchResult
from app.matching.text_normalizer import TextNormalizer


class DefaultFieldMatcher:
    """3-tier cascade: exact / OCR-tolerant exact / sliding-window fuzzy.
    Extracted verbatim from the original OCRService._verify_fields/_match_field/_sliding_fuzzy."""

    def __init__(self, normalizer: TextNormalizer, settings: Settings):
        self._normalizer = normalizer
        self._settings = settings

    def match_all(self, extracted_text: str, fields: dict[str, str]) -> dict[str, MatchResult]:
        norm_text = self._normalizer.normalize(extracted_text)
        ocr_text = self._normalizer.ocr_normalize(extracted_text)
        return {name: self._match_field(norm_text, ocr_text, value) for name, value in fields.items()}

    def _match_field(self, norm_text: str, ocr_text: str, value: str) -> MatchResult:
        norm_value = self._normalizer.normalize(value)
        ocr_value = self._normalizer.ocr_normalize(value)

        if norm_value in norm_text:
            return {"input": value, "match": True, "match_type": "exact", "confidence": 100.0}

        if ocr_value and ocr_value in ocr_text:
            return {"input": value, "match": True, "match_type": "exact_ocr", "confidence": 97.0}

        fuzzy = self._sliding_fuzzy(norm_text, norm_value)
        return {
            "input": value,
            "match": fuzzy["match"],
            "match_type": "fuzzy" if fuzzy["match"] else "none",
            "confidence": fuzzy["confidence"],
        }

    def _sliding_fuzzy(self, text: str, value: str) -> dict:
        text_words = text.split()
        value_words = value.split()
        n = len(value_words)

        if not text_words or not value_words:
            return {"match": False, "confidence": 0.0}

        best = 0.0
        for size in range(max(1, n - 1), n + 2):
            for i in range(max(1, len(text_words) - size + 1)):
                window = " ".join(text_words[i : i + size])
                score = SequenceMatcher(None, value, window).ratio()
                if score > best:
                    best = score

        return {
            "match": best >= self._settings.fuzzy_threshold,
            "confidence": round(best * 100, 2),
        }
