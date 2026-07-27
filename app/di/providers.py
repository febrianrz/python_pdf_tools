import logging

from fastapi import Depends, HTTPException, Request

from app.config import Settings, get_settings
from app.documents.document_loader import CompositeDocumentLoader
from app.documents.image_loader import ImageDocumentLoader
from app.documents.loader_interface import DocumentLoader
from app.documents.pdf_loader import PdfDocumentLoader
from app.matching.field_matcher import DefaultFieldMatcher
from app.matching.field_matcher_interface import FieldMatcher
from app.matching.text_normalizer import TextNormalizer
from app.ocr_engine.ocr_engine_interface import OcrEngineInterface
from app.preprocessing.adaptive_threshold_strategy import AdaptiveThresholdStrategy
from app.preprocessing.aggressive_strategy import AggressiveStrategy
from app.preprocessing.deskew_strategy import DeskewStrategy
from app.preprocessing.fast_strategy import FastStrategy
from app.preprocessing.page_extractor import PageExtractor
from app.preprocessing.quality_scorer import QualityScorer
from app.preprocessing.strategy_interface import PreprocessingStrategy
from app.qr.qr_reader import QrReader
from app.qr.qr_reader_interface import QrReaderInterface
from app.repositories.bullnium_ai_client import BullniumAiClient
from app.repositories.bullnium_ai_client_interface import BullniumAiClientInterface
from app.repositories.djp_client import DjpClient
from app.repositories.djp_client_interface import DjpClientInterface
from app.services.ai_chat.ai_chat_service import AiChatService
from app.services.ai_chat.ai_chat_service_interface import AiChatServiceInterface
from app.services.document_verification.document_verification_service import DocumentVerificationService
from app.services.document_verification.document_verification_service_interface import (
    DocumentVerificationServiceInterface,
)
from app.services.faktur.faktur_service import FakturService
from app.services.faktur.faktur_service_interface import FakturServiceInterface
from app.services.pdf.pdf_service import PdfService
from app.services.pdf.pdf_service_interface import PdfServiceInterface
from app.storage.temp_file_upload_storage import TempFileUploadStorage
from app.storage.upload_storage_interface import UploadStorage

logger = logging.getLogger("ocr")


def get_ocr_engine(request: Request) -> OcrEngineInterface:
    """Retrieves the PaddleOCR singleton built once at startup (see
    app/main.py's lifespan). Equivalent to mrsrv2's singleton() external
    service bindings."""
    engine = request.app.state.ocr_engine
    if engine is None:
        raise HTTPException(status_code=500, detail="OCR engine gagal diinisialisasi. Cek log server.")
    return engine


def get_preprocessing_strategies() -> list[PreprocessingStrategy]:
    return [FastStrategy(), DeskewStrategy(), AdaptiveThresholdStrategy(), AggressiveStrategy()]


def get_page_extractor(
    engine: OcrEngineInterface = Depends(get_ocr_engine),
    strategies: list[PreprocessingStrategy] = Depends(get_preprocessing_strategies),
    settings: Settings = Depends(get_settings),
) -> PageExtractor:
    return PageExtractor(engine, strategies, QualityScorer(), settings, logger)


def get_document_loader(settings: Settings = Depends(get_settings)) -> DocumentLoader:
    return CompositeDocumentLoader(PdfDocumentLoader(settings, logger), ImageDocumentLoader())


def get_field_matcher(settings: Settings = Depends(get_settings)) -> FieldMatcher:
    return DefaultFieldMatcher(TextNormalizer(), settings)


def get_upload_storage(settings: Settings = Depends(get_settings)) -> UploadStorage:
    return TempFileUploadStorage(settings)


def get_document_verification_service(
    document_loader: DocumentLoader = Depends(get_document_loader),
    page_extractor: PageExtractor = Depends(get_page_extractor),
    field_matcher: FieldMatcher = Depends(get_field_matcher),
    upload_storage: UploadStorage = Depends(get_upload_storage),
) -> DocumentVerificationServiceInterface:
    return DocumentVerificationService(document_loader, page_extractor, field_matcher, upload_storage)


def get_pdf_service() -> PdfServiceInterface:
    return PdfService()


def get_qr_reader() -> QrReaderInterface:
    return QrReader()


def get_djp_client() -> DjpClientInterface:
    return DjpClient()


def get_faktur_service(
    qr_reader: QrReaderInterface = Depends(get_qr_reader),
    djp_client: DjpClientInterface = Depends(get_djp_client),
) -> FakturServiceInterface:
    return FakturService(qr_reader, djp_client)


def get_bullnium_ai_client(settings: Settings = Depends(get_settings)) -> BullniumAiClientInterface:
    return BullniumAiClient(settings)


def get_ai_chat_service(
    client: BullniumAiClientInterface = Depends(get_bullnium_ai_client),
    settings: Settings = Depends(get_settings),
) -> AiChatServiceInterface:
    return AiChatService(client, settings)
