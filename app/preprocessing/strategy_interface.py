from typing import Protocol

import numpy as np


class PreprocessingStrategy(Protocol):
    """Contract for one image-preprocessing "layer" in the extraction cascade."""

    name: str

    def process(self, img: np.ndarray) -> np.ndarray: ...
