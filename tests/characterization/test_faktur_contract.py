"""Contract tests for the merged-in faktur endpoints. Not testing real QR/DJP
decoding (needs live fixtures/network) — just the input-validation contract,
which must stay byte-for-byte identical to the pre-refactor Flask service."""


def test_verifikasi_faktur_missing_input(client):
    response = client.post("/verifikasi-faktur")
    assert response.status_code == 400
    assert response.json() == {"error": "No file or url provided"}


def test_verifikasi_faktur_empty_filename(client):
    response = client.post(
        "/verifikasi-faktur",
        files={"file": ("", b"", "application/octet-stream")},
    )
    assert response.status_code == 400
    assert response.json() == {"error": "Empty filename"}


def test_verifikasi_faktur_no_qr_found(client):
    import io

    import numpy as np
    from PIL import Image

    blank = Image.fromarray(np.full((200, 200, 3), 255, dtype=np.uint8))
    buf = io.BytesIO()
    blank.save(buf, format="PNG")
    buf.seek(0)

    response = client.post(
        "/verifikasi-faktur",
        files={"file": ("blank.png", buf, "image/png")},
    )
    assert response.status_code == 404
    assert response.json() == {"error": "QR code tidak ditemukan"}


def test_extract_qr_url_missing_input(client):
    response = client.post("/extract-qr-url")
    assert response.status_code == 400
    assert response.json() == {"error": "No file or url provided"}


def test_extract_qr_url_empty_filename(client):
    response = client.post(
        "/extract-qr-url",
        files={"file": ("", b"", "application/octet-stream")},
    )
    assert response.status_code == 400
    assert response.json() == {"error": "Empty filename"}
