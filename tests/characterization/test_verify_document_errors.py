"""
Error-path characterization tests for POST /verify-document. Locks in the
error status codes and response envelope shapes so the refactor cannot
silently change them.
"""
from pathlib import Path


def test_malformed_fields_string_returns_400(client, ktp_like_image: Path):
    with open(ktp_like_image, "rb") as f:
        response = client.post(
            "/verify-document",
            files={"document": (ktp_like_image.name, f, "image/png")},
            data={"fields": "no colon here at all"},
        )

    assert response.status_code == 400
    body = response.json()
    assert body["detail"] == "Fields tidak valid. Gunakan format: 'nama:nukman,jabatan:manager'"


def test_missing_fields_form_field_returns_422_validation_error(client, ktp_like_image: Path):
    with open(ktp_like_image, "rb") as f:
        response = client.post(
            "/verify-document",
            files={"document": (ktp_like_image.name, f, "image/png")},
        )

    assert response.status_code == 422
    body = response.json()
    assert body["success"] is False
    assert body["message"] == "Validation error"
    assert "detail" in body


def test_missing_document_returns_422_validation_error(client):
    response = client.post("/verify-document", data={"fields": "nama:budi"})

    assert response.status_code == 422
    body = response.json()
    assert body["success"] is False
    assert body["message"] == "Validation error"


def test_unreadable_file_returns_500(client, unreadable_file: Path):
    with open(unreadable_file, "rb") as f:
        response = client.post(
            "/verify-document",
            files={"document": (unreadable_file.name, f, "image/jpeg")},
            data={"fields": "nama:budi"},
        )

    # This HTTPException is raised inside the route/service, caught by
    # FastAPI/Starlette's built-in HTTPException handler (`{"detail": ...}`),
    # NOT the app's custom `global_exception_handler` (which only catches
    # uncaught Exception). This asymmetry (vs the {"success": false, ...}
    # shape used elsewhere) is existing behavior being characterized as-is.
    assert response.status_code == 500
    body = response.json()
    assert "tidak dapat dibaca" in body["detail"]
