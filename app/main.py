import logging
from contextlib import asynccontextmanager

from pathlib import Path

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.config import get_settings
from app.controllers import (
    ai_chat_controller,
    document_verification_controller,
    faktur_controller,
    health_controller,
    pdf_controller,
)
from app.exceptions.ocr_engine_unavailable_exception import OcrEngineUnavailableException
from app.ocr_engine.paddle_ocr_engine import PaddleOcrEngine

logger = logging.getLogger("app")


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    logging.basicConfig(level=settings.log_level)

    try:
        app.state.ocr_engine = PaddleOcrEngine(settings, logger)
    except OcrEngineUnavailableException as exc:
        logger.error("[ERROR] PaddleOCR gagal init: %s", exc)
        app.state.ocr_engine = None

    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="PI23 Python Media Service",
        description=(
            "OCR document verification, PDF manipulation, faktur pajak QR "
            "verification, and Bullnium AI chat proxy."
        ),
        version="1.0.0",
        lifespan=lifespan,
        # Swagger UI's default /docs is replaced by the Scalar UI served
        # from health_controller at that same path.
        docs_url=None,
    )

    # Matches scan-faktur-pajak's original blanket CORS(app) — some of these
    # endpoints (faktur, ai-chat) are called directly from browser JS.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Scalar's JS bundle is served from here instead of a CDN, so /docs
    # renders even when the browser or network blocks third-party scripts.
    static_dir = Path(__file__).resolve().parent / "static"
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

    app.include_router(health_controller.router)
    app.include_router(document_verification_controller.router)
    app.include_router(pdf_controller.router)
    app.include_router(faktur_controller.router)
    app.include_router(ai_chat_controller.router)

    register_exception_handlers(app)
    return app


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(Exception)
    async def global_exception_handler(request, exc):
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": "Internal server error",
                "detail": str(exc),
            },
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request, exc):
        return JSONResponse(
            status_code=422,
            content={
                "success": False,
                "message": "Validation error",
                "detail": str(exc),
            },
        )


app = create_app()
