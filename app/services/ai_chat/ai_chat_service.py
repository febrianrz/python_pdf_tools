from app.config import Settings
from app.repositories.bullnium_ai_client_interface import BullniumAiClientInterface
from app.services.base_service import BaseService
from app.services.result import Result


class AiChatService(BaseService):
    """Proxies chat completions to Bullnium AI. Composes its collaborators
    directly (no separate orchestration layer - matches DocumentVerificationService's
    confirmed convention)."""

    def __init__(self, client: BullniumAiClientInterface, settings: Settings):
        self._client = client
        self._settings = settings

    def chat(self, body: dict, as_html_json: bool) -> Result:
        if not self._settings.bullnium_ai_access_token:
            return self.failed("Access token tidak ditemukan di environment", code=500)

        if not isinstance(body, dict) or "messages" not in body:
            return self.failed("Payload harus memiliki key 'messages'", code=400)

        try:
            response = self._client.send(body["messages"])
        except Exception as e:
            return self.failed(f"Gagal terhubung ke AI chat: {str(e)}", code=500)

        if as_html_json:
            # Upstream's own status code is passed through even on the wrapped path.
            return Result(status=True, code=response.status_code, data={"html": response.text})

        # Raw passthrough: original just relayed upstream's body/status/content-type
        # rather than wrapping it in a JSON envelope.
        return Result(
            status=True,
            code=response.status_code,
            data={"raw_text": response.text, "content_type": response.content_type},
        )
