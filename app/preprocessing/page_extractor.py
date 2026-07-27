import logging

import numpy as np

from app.config import Settings
from app.ocr_engine.ocr_engine_interface import OcrEngineInterface
from app.preprocessing.quality_scorer import QualityScorer
from app.preprocessing.strategy_interface import PreprocessingStrategy


class PageExtractor:
    """Runs preprocessing strategies over a page in order, early-exiting once
    a layer's OCR quality score is high enough, and joins all pages' text.
    Extracted from the original OCRService._extract_page/_extract."""

    def __init__(
        self,
        engine: OcrEngineInterface,
        strategies: list[PreprocessingStrategy],
        scorer: QualityScorer,
        settings: Settings,
        logger: logging.Logger,
    ):
        self._engine = engine
        self._strategies = strategies
        self._scorer = scorer
        self._settings = settings
        self._logger = logger

    def extract(self, pages: list[np.ndarray]) -> str:
        page_texts = [self.extract_page(i + 1, img) for i, img in enumerate(pages)]
        return " ".join(t for t in page_texts if t.strip())

    def extract_page(self, page_num: int, img: np.ndarray) -> str:
        best_text = ""
        best_score = -1.0

        for strategy in self._strategies:
            processed = strategy.process(img.copy())
            text = " ".join(self._engine.recognize(processed))
            score = self._scorer.score(text)
            self._logger.debug("[p%d:%s] score=%.3f %r", page_num, strategy.name, score, text[:70])

            if score > best_score:
                best_score = score
                best_text = text

            if score >= self._settings.early_exit_score:
                self._logger.debug("early exit [p%d:%s]", page_num, strategy.name)
                break

        return best_text
