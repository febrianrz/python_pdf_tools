from typing import Protocol

from app.services.result import Result


class AiChatServiceInterface(Protocol):
    """Contract for proxying chat completions to Bullnium AI, colocated with
    its implementation per this project's convention (no central Contracts/
    folder)."""

    def chat(self, body: dict, as_html_json: bool) -> Result: ...
