from typing import Protocol

import numpy as np

from app.services.result import Result


class FakturServiceInterface(Protocol):
    """Contract for faktur pajak QR verification, colocated with its
    implementation per this project's convention (no central Contracts/ folder)."""

    def verify(self, image: np.ndarray) -> Result: ...

    def extract_qr_url(self, image: np.ndarray) -> Result: ...
