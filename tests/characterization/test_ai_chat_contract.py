"""Contract tests for the merged-in /ai-chat proxy endpoint."""


def test_ai_chat_invalid_json_body(client):
    response = client.post("/ai-chat", content=b"not json", headers={"Content-Type": "application/json"})
    assert response.status_code == 400
    assert response.json() == {"error": "Request body harus JSON"}


def test_ai_chat_missing_access_token(client, monkeypatch):
    # No BULLNIUM_AI_ACCESS_TOKEN configured in the test environment — matches
    # the pre-refactor os.getenv(...) check failing the same way.
    from app.config import get_settings

    get_settings.cache_clear()
    monkeypatch.delenv("BULLNIUM_AI_ACCESS_TOKEN", raising=False)

    response = client.post("/ai-chat", json={"messages": [{"role": "user", "content": "hi"}]})
    assert response.status_code == 500
    assert response.json() == {"error": "Access token tidak ditemukan di environment"}

    get_settings.cache_clear()
