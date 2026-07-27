from functools import partial

import cv2
import numpy as np
import requests
from anyio import to_thread
from fastapi import APIRouter, Depends, Request, UploadFile
from fastapi.responses import JSONResponse
from pdf2image import convert_from_bytes
from starlette.datastructures import UploadFile as StarletteUploadFile

from app.di.providers import get_faktur_service
from app.exceptions.faktur_input_error import FakturInputError
from app.services.faktur.faktur_service_interface import FakturServiceInterface
from app.services.result import Result

router = APIRouter()


def _decode_image_bytes(content: bytes) -> np.ndarray | None:
    arr = np.frombuffer(content, dtype=np.uint8)
    return cv2.imdecode(arr, cv2.IMREAD_COLOR)


def _first_page_from_pdf_bytes(pdf_bytes: bytes) -> np.ndarray:
    images = convert_from_bytes(pdf_bytes, first_page=1, last_page=1)
    return cv2.cvtColor(np.array(images[0]), cv2.COLOR_RGB2BGR)


async def _extract_file_and_url(request: Request) -> tuple[UploadFile | None, str | None]:
    """Flask's `request.files.get("file")` + `request.form.get("url")` /
    `request.json.get("url")` accepted either a multipart upload or a JSON
    body with a url. Sniff the content-type to replicate that flexibility."""
    content_type = request.headers.get("content-type", "")
    if content_type.startswith("multipart/form-data") or content_type.startswith("application/x-www-form-urlencoded"):
        form = await request.form()
        file = form.get("file")
        url = form.get("url")
        # request.form() always yields starlette's UploadFile (not fastapi's
        # wrapper subclass) since this bypasses FastAPI's File(...) dependency.
        return (file if isinstance(file, StarletteUploadFile) else None), url
    if content_type.startswith("application/json"):
        try:
            body = await request.json()
        except Exception:
            body = {}
        return None, (body.get("url") if isinstance(body, dict) else None)
    return None, None


async def _load_verifikasi_input(file: UploadFile | None, url: str | None) -> np.ndarray:
    if not file and not url:
        raise FakturInputError("No file or url provided", 400)

    if file:
        if not file.filename:
            raise FakturInputError("Empty filename", 400)
        content = await file.read()
        if file.filename.lower().endswith(".pdf"):
            image = _first_page_from_pdf_bytes(content)
        else:
            image = _decode_image_bytes(content)
    elif url:
        resp = requests.get(url, timeout=15)
        if resp.status_code != 200:
            raise FakturInputError("Failed to download PDF from url", 400)
        image = _first_page_from_pdf_bytes(resp.content)
    else:
        raise FakturInputError("No file or url provided", 400)

    if image is None:
        raise FakturInputError(
            "Gagal membaca gambar dari file. Pastikan file yang diupload atau hasil konversi PDF "
            "valid dan berformat gambar.",
            400,
        )
    return image


async def _load_extract_input(file: UploadFile | None, url: str | None) -> np.ndarray | None:
    if not file and not url:
        raise FakturInputError("No file or url provided", 400)

    if file:
        if not file.filename:
            raise FakturInputError("Empty filename", 400)
        content = await file.read()
        image = _decode_image_bytes(content)
    elif url:
        resp = requests.get(url, timeout=15)
        if resp.status_code != 200:
            raise FakturInputError("Failed to download PDF from url", 400)
        image = _first_page_from_pdf_bytes(resp.content)
    else:
        raise FakturInputError("No file or url provided", 400)

    return image


def _result_to_response(result: Result) -> JSONResponse:
    if result.status:
        return JSONResponse(content=result.data, status_code=200)
    body = result.data if result.data else {"error": result.message}
    return JSONResponse(content=body, status_code=result.code)


@router.post("/verifikasi-faktur")
async def verifikasi_faktur(
    request: Request,
    service: FakturServiceInterface = Depends(get_faktur_service),
):
    file, url = await _extract_file_and_url(request)
    try:
        image = await _load_verifikasi_input(file, url)
    except FakturInputError as e:
        return JSONResponse(content=e.body, status_code=e.http_status)

    result = await to_thread.run_sync(partial(service.verify, image))
    return _result_to_response(result)


@router.post("/extract-qr-url")
async def extract_qr_url(
    request: Request,
    service: FakturServiceInterface = Depends(get_faktur_service),
):
    file, url = await _extract_file_and_url(request)
    try:
        image = await _load_extract_input(file, url)
    except FakturInputError as e:
        return JSONResponse(content=e.body, status_code=e.http_status)

    result = await to_thread.run_sync(partial(service.extract_qr_url, image))
    return _result_to_response(result)
