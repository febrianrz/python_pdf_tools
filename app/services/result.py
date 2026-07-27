from dataclasses import dataclass
from typing import Any, Callable


@dataclass(frozen=True)
class Result:
    """Uniform service-layer result envelope.

    Python translation of mrsrv2's ResultHelper trait array shape
    (status/code/message/data/resource) — services return this instead of
    raising for expected/business failures; only the controller translates
    it into an HTTP response.
    """

    status: bool
    code: int
    message: str | None = None
    data: Any = None
    resource: str | None = None


class ResultHelper:
    """Mixin providing Result builders — mirrors mrsrv2's ResultHelper trait
    (okResult/failedResult/unprocessableResult/...) and its pipeThrough()."""

    def ok(self, message: str = "Success", data: Any = None, resource: str | None = None) -> Result:
        return Result(status=True, code=200, message=message, data=data if data is not None else {}, resource=resource)

    def invalid_input(self, message: str, data: Any = None) -> Result:
        return Result(status=False, code=400, message=message, data=data if data is not None else {})

    def unprocessable(self, message: str, data: Any = None) -> Result:
        return Result(status=False, code=422, message=message, data=data if data is not None else {})

    def unavailable(self, message: str) -> Result:
        return Result(status=False, code=503, message=message)

    def failed(self, message: str, code: int = 500, data: Any = None) -> Result:
        return Result(status=False, code=code, message=message, data=data if data is not None else {})

    def pipe_through(self, *steps: Callable[[], Result]) -> Result:
        """Railway-oriented: run steps in order, short-circuit on first non-ok Result."""
        result = self.ok()
        for step in steps:
            result = step()
            if not result.status:
                return result
        return result
