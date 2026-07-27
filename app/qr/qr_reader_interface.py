from typing import Protocol

import numpy as np


class QrReaderInterface(Protocol):
    """Contract for decoding QR codes out of a BGR image, colocated with its
    implementation per this project's convention (no central Contracts/ folder)."""

    def decode_basic(self, image: np.ndarray) -> list: ...

    def decode_with_fallback(self, image: np.ndarray) -> list: ...
