"""
Golden-path characterization tests for POST /verify-document. These lock in
the exact response contract documented in DOKUMENTASI.md:

{
  "success": true,
  "data": {
    "extracted_text": "...",
    "results": {"<field>": {"input": ..., "match": ..., "match_type": ..., "confidence": ...}},
    "overall_match": true|false
  }
}

Originally written against the pre-refactor main.py/services/ocr_service.py
God-class; they must keep passing UNMODIFIED against the refactored
app/ package to prove behavioral parity.
"""
from pathlib import Path


def _post_verify(client, file_path: Path, content_type: str, fields: str):
    with open(file_path, "rb") as f:
        return client.post(
            "/verify-document",
            files={"document": (file_path.name, f, content_type)},
            data={"fields": fields},
        )


def test_image_document_matches_exact_and_ocr_tolerant_fields(client, ktp_like_image: Path):
    response = _post_verify(
        client,
        ktp_like_image,
        "image/png",
        fields="nama:BUDI SANTOSO,nik:3201234567890001",
    )

    assert response.status_code == 200
    body = response.json()

    assert body["success"] is True
    data = body["data"]
    assert set(data.keys()) == {"extracted_text", "results", "overall_match"}
    assert isinstance(data["extracted_text"], str) and data["extracted_text"].strip()

    assert set(data["results"].keys()) == {"nama", "nik"}
    for field_name, expected_input in [("nama", "BUDI SANTOSO"), ("nik", "3201234567890001")]:
        result = data["results"][field_name]
        assert set(result.keys()) == {"input", "match", "match_type", "confidence"}
        assert result["input"] == expected_input
        assert result["match"] is True
        assert result["match_type"] in ("exact", "exact_ocr", "fuzzy")
        assert isinstance(result["confidence"], (int, float))

    assert data["overall_match"] is True


def test_field_not_present_in_document_yields_no_match(client):
    import tempfile

    from PIL import Image, ImageDraw, ImageFont

    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "blank_ish.png"
        img = Image.new("RGB", (400, 120), color="white")
        draw = ImageDraw.Draw(img)
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 30)
        draw.text((10, 30), "HALAMAN KOSONG TANPA DATA", fill="black", font=font)
        img.save(path)

        response = _post_verify(client, path, "image/png", fields="nomor_tidak_ada:ZZZQQQXXX999")

    assert response.status_code == 200
    body = response.json()
    result = body["data"]["results"]["nomor_tidak_ada"]
    assert result["match"] is False
    assert result["match_type"] == "none"
    assert body["data"]["overall_match"] is False


def test_pdf_document_is_accepted_and_extracts_text(client, simple_pdf: Path):
    response = _post_verify(client, simple_pdf, "application/pdf", fields="nama:BUDI SANTOSO")

    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["data"]["results"]["nama"]["match"] is True
