import json
from functools import partial

from anyio import to_thread
from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi.responses import StreamingResponse

from app.di.providers import get_pdf_service
from app.services.pdf.pdf_service_interface import PdfServiceInterface

router = APIRouter()


@router.post("/add-footnote")
async def add_footnote(
    file: UploadFile = File(...),
    note: str = Form(...),
    position: str = Form(default="bottom_left"),
    align: str = Form(default="left"),
    service: PdfServiceInterface = Depends(get_pdf_service),
):
    """
    Add footnote to PDF while preserving annotations.

    Args:
        file: PDF file to process
        note: Footnote text to add
        position: Footnote position - bottom_left (default), bottom_right, top_left, top_right
        align: Text alignment - left (default), right, center, justify

    Returns:
        PDF file with footnote added
    """
    content = await file.read()
    try:
        output_bytes, debug_pages = await to_thread.run_sync(
            partial(service.add_footnote, content, note, position, align)
        )
    except Exception as e:
        # Preserves the pre-refactor contract: PDF processing failures return
        # a 200 with {"status": false, ...}, not an HTTP error status.
        return {"status": False, "message": f"Error processing PDF: {str(e)}"}

    return StreamingResponse(
        iter([output_bytes]),
        media_type="application/pdf",
        headers={
            "Content-Disposition": "attachment; filename=output.pdf",
            "X-Page-Debug": json.dumps(debug_pages),
        },
    )


@router.post("/page-info")
async def page_info(
    file: UploadFile = File(...),
    service: PdfServiceInterface = Depends(get_pdf_service),
):
    """Return page metadata for debugging: rotation, rect, mediabox per page."""
    content = await file.read()
    return await to_thread.run_sync(partial(service.page_info, content))
