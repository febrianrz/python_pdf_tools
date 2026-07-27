from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class BullniumAiResponse:
    status_code: int
    text: str
    content_type: str | None


class BullniumAiClientInterface(Protocol):
    """Contract for proxying chat completions to Bullnium AI, colocated with
    its implementation per this project's convention (no central Contracts/
    folder)."""

    def send(self, messages: list) -> BullniumAiResponse: ...
