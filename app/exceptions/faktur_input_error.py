class FakturInputError(Exception):
    """Raised when the incoming file/url for a faktur endpoint can't be turned
    into a decodable image (missing input, empty filename, failed download).
    Carries the exact HTTP status + JSON body the pre-refactor Flask app used,
    since these endpoints have external callers depending on that contract."""

    def __init__(self, message: str, http_status: int, extra: dict | None = None):
        super().__init__(message)
        self.message = message
        self.http_status = http_status
        self.body = {"error": message, **(extra or {})}
