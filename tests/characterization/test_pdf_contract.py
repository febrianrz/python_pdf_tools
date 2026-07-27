"""Contract tests for the merged-in PDF endpoints (/add-footnote, /page-info).
Not testing footnote rendering quality — just that the routes are wired
correctly and return the expected shapes/status codes."""
import io

import fitz
import pytest


@pytest.fixture
def simple_pdf_bytes() -> bytes:
    doc = fitz.open()
    doc.new_page(width=400, height=600)
    data = doc.tobytes()
    doc.close()
    return data


def test_add_footnote_returns_pdf(client, simple_pdf_bytes):
    response = client.post(
        "/add-footnote",
        files={"file": ("input.pdf", io.BytesIO(simple_pdf_bytes), "application/pdf")},
        data={"note": "contract test footnote"},
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert "X-Page-Debug" in response.headers


def test_add_footnote_invalid_pdf_returns_200_with_status_false(client):
    response = client.post(
        "/add-footnote",
        files={"file": ("input.pdf", io.BytesIO(b"not a pdf"), "application/pdf")},
        data={"note": "x"},
    )
    # Preserves the pre-refactor contract: processing failures are a 200
    # with {"status": false, ...}, not an HTTP error status.
    assert response.status_code == 200
    body = response.json()
    assert body["status"] is False
    assert "message" in body


def test_page_info_returns_page_metadata(client, simple_pdf_bytes):
    response = client.post(
        "/page-info",
        files={"file": ("input.pdf", io.BytesIO(simple_pdf_bytes), "application/pdf")},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["page_count"] == 1
    assert body["pages"][0]["page"] == 0
