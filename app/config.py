from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Centralized, env-overridable configuration.

    Every default below is the exact hardcoded value the pre-refactor code used
    (OCRService class constants + main.py's TEMP_DIR), so a deployment with no
    .env behaves identically to before this settings layer existed.
    """

    model_config = SettingsConfigDict(env_prefix="OCR_", env_file=".env", extra="ignore")

    fuzzy_threshold: float = 0.80
    early_exit_score: float = 0.95
    min_ocr_confidence: float = 0.60
    max_pdf_pages: int = 10
    pdf_render_dpi: int = 200
    temp_dir: str = "temp"

    paddle_det_model: str = "PP-OCRv5_mobile_det"
    paddle_rec_model: str = "en_PP-OCRv5_mobile_rec"
    paddle_lang: str = "en"

    log_level: str = "INFO"

    # Shared secret for the `Authorization: Bearer <api_key>` check on
    # /verify-document (see app/security/api_key_auth.py). Empty string
    # disables auth — matches pre-auth behavior for local/dev use.
    api_key: str = ""

    # Bullnium AI Chat access token for /ai-chat (see app/repositories/bullnium_ai_client.py).
    # No OCR_ prefix — keeps the exact env var name the pre-merge scan-faktur-pajak service used.
    bullnium_ai_access_token: str = Field(default="", validation_alias="BULLNIUM_AI_ACCESS_TOKEN")


@lru_cache
def get_settings() -> Settings:
    return Settings()
