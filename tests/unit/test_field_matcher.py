from app.config import Settings
from app.matching.field_matcher import DefaultFieldMatcher
from app.matching.text_normalizer import TextNormalizer


def make_matcher() -> DefaultFieldMatcher:
    return DefaultFieldMatcher(TextNormalizer(), Settings())


def test_exact_match_yields_confidence_100():
    matcher = make_matcher()
    result = matcher.match_all("REPUBLIK INDONESIA BUDI SANTOSO", {"nama": "Budi Santoso"})["nama"]
    assert result == {"input": "Budi Santoso", "match": True, "match_type": "exact", "confidence": 100.0}


def test_ocr_tolerant_exact_match_yields_confidence_97():
    # 'l' commonly OCR-misread for '1' — DOKUMENTASI.md's documented example.
    result = make_matcher().match_all("NIK 320l234567890001", {"nik": "3201234567890001"})["nik"]
    assert result["match"] is True
    assert result["match_type"] == "exact_ocr"
    assert result["confidence"] == 97.0


def test_fuzzy_match_above_threshold():
    result = make_matcher().match_all("Nama tertulis budi santos di dokumen", {"nama": "budi santoso"})["nama"]
    assert result["match_type"] in ("fuzzy", "exact", "exact_ocr")
    assert result["match"] is True
    assert result["confidence"] >= 80.0


def test_no_match_below_fuzzy_threshold():
    result = make_matcher().match_all("dokumen ini tidak berkaitan sama sekali", {"nik": "9999999999999999"})["nik"]
    assert result == {"input": "9999999999999999", "match": False, "match_type": "none", "confidence": result["confidence"]}
    assert result["confidence"] < 80.0


def test_fuzzy_threshold_boundary_is_configurable():
    settings = Settings(fuzzy_threshold=0.0)
    matcher = DefaultFieldMatcher(TextNormalizer(), settings)
    result = matcher.match_all("completely unrelated text", {"field": "zzz"})["field"]
    assert result["match"] is True  # threshold 0.0 -> any similarity score qualifies
