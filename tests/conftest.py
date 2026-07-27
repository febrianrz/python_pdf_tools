"""
Shared fixtures for the OCR project test suite.

Characterization tests in tests/characterization/ run against the real
FastAPI app + real PaddleOCR engine (models are expected to already be
cached locally) — they are integration tests, not mocked unit tests, since
their whole purpose is to lock in the *current* end-to-end behavior before
refactoring services/ocr_service.py.
"""
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw, ImageFont

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

FONT_PATH = "/System/Library/Fonts/Supplemental/Arial.ttf"


@pytest.fixture(scope="session")
def client():
    """TestClient as a context manager so FastAPI's lifespan (which builds
    the PaddleOCR singleton) actually runs — plain TestClient(app) does not
    trigger startup/shutdown events."""
    from main import app

    with TestClient(app) as c:
        yield c


def _font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_PATH, size)


def render_text_image(lines: list[str], path: Path, width: int = 900, line_height: int = 60) -> Path:
    """Render plain black text on a white background — clean input PaddleOCR can read reliably."""
    height = line_height * (len(lines) + 1)
    img = Image.new("RGB", (width, height), color="white")
    draw = ImageDraw.Draw(img)
    font = _font(36)
    y = 20
    for line in lines:
        draw.text((20, y), line, fill="black", font=font)
        y += line_height
    img.save(path)
    return path


@pytest.fixture
def tmp_images_dir(tmp_path: Path) -> Path:
    d = tmp_path / "fixtures"
    d.mkdir()
    return d


@pytest.fixture
def ktp_like_image(tmp_images_dir: Path) -> Path:
    """A small synthetic document containing a name and an ID-number-shaped field,
    mirroring the DOKUMENTASI.md example (nama / nik) without using any real PII."""
    return render_text_image(
        lines=[
            "SURAT KETERANGAN VERIFIKASI",
            "NAMA : BUDI SANTOSO",
            "NIK  : 3201234567890001",
            "JABATAN : STAFF PROCUREMENT",
        ],
        path=tmp_images_dir / "ktp_like.png",
    )


@pytest.fixture
def unreadable_file(tmp_images_dir: Path) -> Path:
    path = tmp_images_dir / "not_an_image.jpg"
    path.write_bytes(b"this is not a valid image file")
    return path


@pytest.fixture
def simple_pdf(tmp_images_dir: Path) -> Path:
    """A 1-page PDF built from the same synthetic document, to exercise the PDF branch."""
    import fitz

    png_path = render_text_image(
        lines=[
            "KONTRAK KERJA SAMA",
            "NAMA : BUDI SANTOSO",
            "NIK  : 3201234567890001",
        ],
        path=tmp_images_dir / "contract_page.png",
    )
    pdf_path = tmp_images_dir / "contract.pdf"
    doc = fitz.open()
    img = Image.open(png_path)
    page = doc.new_page(width=img.width, height=img.height)
    page.insert_image(page.rect, filename=str(png_path))
    doc.save(pdf_path)
    doc.close()
    return pdf_path
