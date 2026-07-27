import logging
from pathlib import Path

import fitz
import pytest

from app.config import Settings
from app.documents.document_loader import CompositeDocumentLoader
from app.documents.image_loader import ImageDocumentLoader
from app.documents.pdf_loader import PdfDocumentLoader
from app.exceptions.unreadable_document_exception import UnreadableDocumentException

logger = logging.getLogger("test")


def make_pdf(path: Path, page_count: int) -> Path:
    doc = fitz.open()
    for i in range(page_count):
        page = doc.new_page(width=200, height=200)
        page.insert_text((20, 100), f"page {i + 1}")
    doc.save(path)
    doc.close()
    return path


def test_pdf_loader_caps_at_max_pdf_pages(tmp_path: Path):
    pdf_path = make_pdf(tmp_path / "eleven_pages.pdf", page_count=11)
    settings = Settings(max_pdf_pages=10)
    loader = PdfDocumentLoader(settings, logger)

    pages = loader.load_pages(str(pdf_path))

    assert len(pages) == 10


def test_pdf_loader_returns_all_pages_when_under_the_cap(tmp_path: Path):
    pdf_path = make_pdf(tmp_path / "three_pages.pdf", page_count=3)
    loader = PdfDocumentLoader(Settings(), logger)

    pages = loader.load_pages(str(pdf_path))

    assert len(pages) == 3


def test_image_loader_raises_on_unreadable_file(tmp_path: Path):
    bad_file = tmp_path / "not_an_image.jpg"
    bad_file.write_bytes(b"garbage")

    with pytest.raises(UnreadableDocumentException):
        ImageDocumentLoader().load_pages(str(bad_file))


def test_composite_loader_dispatches_by_extension(tmp_path: Path):
    pdf_path = make_pdf(tmp_path / "one_page.pdf", page_count=1)
    settings = Settings()
    composite = CompositeDocumentLoader(PdfDocumentLoader(settings, logger), ImageDocumentLoader())

    pages = composite.load_pages(str(pdf_path))

    assert len(pages) == 1
