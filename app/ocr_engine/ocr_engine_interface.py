from typing import Protocol

import numpy as np


class OcrEngineInterface(Protocol):
    """Capability contract for a text-recognition engine — decouples callers
    from PaddleOCR specifically (Interface Segregation, colocated with its
    implementation per mrsrv2 convention)."""

    def recognize(self, image: np.ndarray) -> list[str]:
        """Return confidence-filtered, stripped text lines detected in `image`."""
        ...
