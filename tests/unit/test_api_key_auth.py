import pytest
from fastapi import HTTPException

from app.config import Settings
from app.security.api_key_auth import require_api_key


def test_auth_disabled_when_api_key_empty():
    settings = Settings(api_key="")
    require_api_key(authorization=None, settings=settings)  # must not raise


def test_correct_bearer_token_is_allowed():
    settings = Settings(api_key="secret123")
    require_api_key(authorization="Bearer secret123", settings=settings)  # must not raise


def test_missing_authorization_header_is_rejected():
    settings = Settings(api_key="secret123")
    with pytest.raises(HTTPException) as exc_info:
        require_api_key(authorization=None, settings=settings)
    assert exc_info.value.status_code == 401


def test_wrong_token_is_rejected():
    settings = Settings(api_key="secret123")
    with pytest.raises(HTTPException) as exc_info:
        require_api_key(authorization="Bearer wrong-token", settings=settings)
    assert exc_info.value.status_code == 401


def test_missing_bearer_prefix_is_rejected():
    settings = Settings(api_key="secret123")
    with pytest.raises(HTTPException) as exc_info:
        require_api_key(authorization="secret123", settings=settings)
    assert exc_info.value.status_code == 401


def test_verify_document_endpoint_enforces_auth_when_api_key_configured(client, ktp_like_image):
    from app.config import get_settings
    from main import app

    app.dependency_overrides[get_settings] = lambda: Settings(api_key="secret123")
    try:
        with open(ktp_like_image, "rb") as f:
            response = client.post(
                "/verify-document",
                files={"document": (ktp_like_image.name, f, "image/png")},
                data={"fields": "nama:budi"},
            )
        assert response.status_code == 401
        assert response.json()["detail"] == "Unauthorized"
    finally:
        app.dependency_overrides.pop(get_settings, None)
