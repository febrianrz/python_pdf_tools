import logging

import numpy as np
from paddleocr import PaddleOCR

from app.config import Settings
from app.exceptions.ocr_engine_unavailable_exception import OcrEngineUnavailableException


class PaddleOcrEngine:
    """Adapter around PaddleOCR — construction + result-shape parsing,
    extracted from the original OCRService.__init__/_run_ocr."""

    def __init__(self, settings: Settings, logger: logging.Logger):
        self._settings = settings
        self._logger = logger
        try:
            self._ocr = PaddleOCR(
                use_doc_orientation_classify=False,
                use_doc_unwarping=False,
                use_textline_orientation=False,
                text_detection_model_name=settings.paddle_det_model,
                text_recognition_model_name=settings.paddle_rec_model,
                lang=settings.paddle_lang,
                # oneDNN + the PIR executor in paddlepaddle 3.3.1 can't convert
                # ArrayAttribute<DoubleAttribute> for these models ("Unimplemented
                # ConvertPirAttribute2RuntimeAttribute ... onednn_instruction.cc"),
                # so mkldnn acceleration is disabled to fall back to the plain executor.
                enable_mkldnn=False,
            )
        except Exception as exc:
            raise OcrEngineUnavailableException(str(exc)) from exc

    def recognize(self, image: np.ndarray) -> list[str]:
        result = self._ocr.predict(image)
        if not result:
            return []

        lines: list[str] = []
        for item in result:
            # PaddleOCR v3 — PaddleOCRResult object
            if hasattr(item, "rec_texts") and hasattr(item, "rec_scores"):
                for text, score in zip(item.rec_texts, item.rec_scores):
                    if score >= self._settings.min_ocr_confidence and text.strip():
                        lines.append(text.strip())
            elif isinstance(item, dict):
                for key in ("rec_texts", "text", "texts"):
                    if key in item:
                        lines.extend(str(t) for t in item[key] if str(t).strip())
                        break
            elif isinstance(item, list):
                for word_info in item:
                    if isinstance(word_info, (list, tuple)) and len(word_info) > 1:
                        tp = word_info[1]
                        t = str(tp[0] if isinstance(tp, (list, tuple)) else tp).strip()
                        if t:
                            lines.append(t)

        return lines
