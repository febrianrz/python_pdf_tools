from app.preprocessing.quality_scorer import QualityScorer


def test_empty_text_scores_zero():
    assert QualityScorer().score("") == 0.0
    assert QualityScorer().score("   ") == 0.0


def test_clean_long_text_scores_near_one():
    scorer = QualityScorer()
    text = " ".join(["word"] * 25)  # >=20 words -> word_bonus capped at 1.0, all clean chars
    assert scorer.score(text) == 1.0


def test_noisy_short_text_scores_lower_than_clean_long_text():
    scorer = QualityScorer()
    clean_long = scorer.score(" ".join(["word"] * 25))
    noisy_short = scorer.score("@#$% ??")
    assert noisy_short < clean_long


def test_score_formula_matches_documented_weighting():
    # clean_ratio * 0.7 + word_bonus * 0.3, word_bonus = min(1.0, word_count / 20)
    scorer = QualityScorer()
    text = "abc def"  # 2 words, fully clean
    expected = 1.0 * 0.7 + (2 / 20) * 0.3
    assert scorer.score(text) == expected
