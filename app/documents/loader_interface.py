from typing import Protocol

import numpy as np


class DocumentLoader(Protocol):
    """Contract for loading a document file into one BGR image per page."""

    def load_pages(self, file_path: str) -> list[np.ndarray]: ...
