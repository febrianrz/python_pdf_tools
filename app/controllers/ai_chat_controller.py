from functools import partial

from anyio import to_thread
from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse, Response

from app.di.providers import get_ai_chat_service
from app.services.ai_chat.ai_chat_service_interface import AiChatServiceInterface

router = APIRouter()


@router.post("/ai-chat")
async def ai_chat(
    request: Request,
    service: AiChatServiceInterface = Depends(get_ai_chat_service),
):
    """
    Endpoint untuk meneruskan chat ke Bullnium AI Chat.
    Body harus JSON dengan format yang sesuai dengan https://ai.bullnium.com/api/chat/completions
    Query/body opsional: as_html_json=true untuk membungkus response HTML dalam JSON {"html": ...}
    """
    try:
        body = await request.json()
    except Exception:
        return JSONResponse(content={"error": "Request body harus JSON"}, status_code=400)

    as_html_json = (isinstance(body, dict) and body.get("as_html_json") is True) or (
        request.query_params.get("as_html_json", "false").lower() == "true"
    )

    result = await to_thread.run_sync(partial(service.chat, body, as_html_json))

    if not result.status:
        error_body = result.data if result.data else {"error": result.message}
        return JSONResponse(content=error_body, status_code=result.code)

    if "raw_text" in result.data:
        return Response(
            content=result.data["raw_text"],
            status_code=result.code,
            media_type=result.data.get("content_type"),
        )

    return JSONResponse(content={"html": result.data["html"]}, status_code=result.code)
