from fastapi import Depends, Header, HTTPException

from app.config import Settings, get_settings


def require_api_key(
    authorization: str | None = Header(default=None),
    settings: Settings = Depends(get_settings),
) -> None:
    """Shared-secret auth for service-to-service calls (e.g. from the vendor
    backend). Disabled when settings.api_key is empty, matching the
    pre-auth behavior for local/dev use."""
    if not settings.api_key:
        return

    if authorization != f"Bearer {settings.api_key}":
        raise HTTPException(status_code=401, detail="Unauthorized")
