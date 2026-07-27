import numpy as np
import pytest

from app.preprocessing.adaptive_threshold_strategy import AdaptiveThresholdStrategy
from app.preprocessing.aggressive_strategy import AggressiveStrategy
from app.preprocessing.deskew import deskew
from app.preprocessing.deskew_strategy import DeskewStrategy
from app.preprocessing.fast_strategy import FastStrategy

STRATEGIES = [FastStrategy(), DeskewStrategy(), AdaptiveThresholdStrategy(), AggressiveStrategy()]


def sample_image() -> np.ndarray:
    rng = np.random.default_rng(seed=42)
    img = rng.integers(0, 255, size=(100, 150, 3), dtype=np.uint8)
    return img


@pytest.mark.parametrize("strategy", STRATEGIES, ids=lambda s: s.name)
def test_strategy_returns_2x_resized_3channel_bgr(strategy):
    img = sample_image()
    result = strategy.process(img)

    assert result.dtype == np.uint8
    assert result.shape == (200, 300, 3)


@pytest.mark.parametrize("strategy", STRATEGIES, ids=lambda s: s.name)
def test_strategy_does_not_mutate_input(strategy):
    img = sample_image()
    original = img.copy()
    strategy.process(img)
    assert np.array_equal(img, original)


def test_strategy_names_are_distinct_and_documented():
    names = {s.name for s in STRATEGIES}
    assert names == {"fast", "deskew", "adaptive", "aggressive"}


def test_deskew_returns_same_shape_when_no_lines_detected():
    # A blank/uniform image has no Hough lines -> deskew() must return input unchanged.
    img = np.full((80, 120, 3), 255, dtype=np.uint8)
    result = deskew(img)
    assert result.shape == img.shape
    assert np.array_equal(result, img)
