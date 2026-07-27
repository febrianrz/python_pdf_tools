import requests

from app.config import Settings
from app.repositories.bullnium_ai_client_interface import BullniumAiResponse

_ENDPOINT = "https://ai.bullnium.com/api/chat/completions"


class BullniumAiClient:
    def __init__(self, settings: Settings):
        self._settings = settings

    def send(self, messages: list) -> BullniumAiResponse:
        payload = {"model": "openai-large", "messages": messages}
        headers = {"Authorization": f"Bearer {self._settings.bullnium_ai_access_token}"}
        response = requests.post(_ENDPOINT, data=payload, headers=headers, timeout=30)
        return BullniumAiResponse(
            status_code=response.status_code,
            text=response.text,
            content_type=response.headers.get("Content-Type"),
        )
