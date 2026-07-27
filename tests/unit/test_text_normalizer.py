from app.matching.text_normalizer import TextNormalizer


def test_normalize_lowercases_and_strips_punctuation():
    normalizer = TextNormalizer()
    assert normalizer.normalize("Budi, Santoso!!  123") == "budi santoso 123"


def test_normalize_collapses_whitespace():
    normalizer = TextNormalizer()
    assert normalizer.normalize("a   b\tc\n d") == "a b c d"


def test_ocr_normalize_canonicalizes_confusable_characters():
    # Table from DOKUMENTASI.md: o/0, i/1/l, s/5, b/8, g/6
    normalizer = TextNormalizer()
    assert normalizer.ocr_normalize("o0") == "00"
    assert normalizer.ocr_normalize("i1l") == "111"
    assert normalizer.ocr_normalize("s5") == "55"
    assert normalizer.ocr_normalize("b8") == "88"
    assert normalizer.ocr_normalize("g6") == "66"


def test_ocr_normalize_matches_documented_example():
    # DOKUMENTASI.md: "320l234" (OCR-misread) should normalize the same as "3201234"
    normalizer = TextNormalizer()
    assert normalizer.ocr_normalize("320l234") == normalizer.ocr_normalize("3201234")
