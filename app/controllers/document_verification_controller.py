from functools import partial

from anyio import to_thread
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import JSONResponse

from app.di.providers import get_document_verification_service
from app.schemas.verify_document_request import parse_fields_dependency
from app.schemas.verify_document_response import VerifyDocumentResponse
from app.security.api_key_auth import require_api_key
from app.services.document_verification.document_verification_service_interface import (
    DocumentVerificationServiceInterface,
)

router = APIRouter()


@router.post("/verify-document", response_model=VerifyDocumentResponse, dependencies=[Depends(require_api_key)])
async def verify_document(
    document: UploadFile = File(...),
    fields: dict[str, str] = Depends(parse_fields_dependency),
    service: DocumentVerificationServiceInterface = Depends(get_document_verification_service),
) -> JSONResponse:
    # Run the heavy OCR pipeline off the event loop thread, same as the original.
    result = await to_thread.run_sync(partial(service.verify, document, fields))

    if result.status:
        return JSONResponse(content={"success": True, "data": result.data})

    raise HTTPException(status_code=result.code, detail=result.message)
