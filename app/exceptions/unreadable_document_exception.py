class UnreadableDocumentException(Exception):
    """Raised when a document file cannot be decoded as an image or PDF."""

    def __init__(self, file_path: str):
        self.file_path = file_path
        super().__init__(f"File tidak dapat dibaca: {file_path}")
