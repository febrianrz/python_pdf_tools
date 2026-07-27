# PI23 Python Media Service

FastAPI service consolidating three previously-separate tools:

- **PDF manipulation** (PyMuPDF) — add footnotes while preserving annotations, inspect page geometry.
- **OCR document verification** (PaddleOCR) — verify uploaded documents against expected field values.
- **Faktur pajak QR verification** — decode faktur pajak QR codes, cross-check against DJP, extract fields via OCR fallback.
- **Bullnium AI chat proxy** — relay chat completions to Bullnium AI.

## Architecture

Layered, following `controllers -> services -> repositories`, with FastAPI's
`Depends` doing the wiring (see `app/di/providers.py`):

```
app/
  controllers/    # thin HTTP layer: parse request, call a service, shape the response
  services/       # business logic per feature (document_verification, pdf, faktur, ai_chat)
  repositories/   # external I/O boundary: djp_client, bullnium_ai_client
  qr/             # QR decode (opencv + pyzbar)
  documents/, matching/, preprocessing/, ocr_engine/, storage/   # OCR pipeline internals
  exceptions/, schemas/, security/, di/, config.py
```

Every service/repository is defined as an interface (`*_interface.py`, a
`typing.Protocol`) colocated with its implementation, and injected via a
`get_*` provider in `app/di/providers.py` — no central `Contracts/` folder.
Services return a `Result` (`app/services/result.py`); controllers translate
that into the exact HTTP response shape each endpoint has always returned.

## Setup

```bash
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Running locally

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8002
```

Docs (Scalar UI) at `http://localhost:8002/`, health check at `/health`.

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Health check — `{"status": "ok"}` |
| GET | `/` | API docs (Scalar) |
| POST | `/verify-document` | OCR-verify an uploaded document against expected fields (requires `Authorization: Bearer <OCR_API_KEY>` when set) |
| POST | `/add-footnote` | Add a footnote to a PDF, preserving annotations |
| POST | `/page-info` | Return per-page rotation/rect/mediabox for a PDF |
| POST | `/verifikasi-faktur` | Decode a faktur pajak QR (file upload or `url`), cross-check with DJP |
| POST | `/extract-qr-url` | Decode a faktur pajak QR and return the raw URL/data |
| POST | `/ai-chat` | Proxy a chat completion to Bullnium AI |

See `/` (Scalar docs) for full request/response schemas.

## Environment variables

See `.env.example`. Notably `OCR_API_KEY` (verify-document auth secret) and
`BULLNIUM_AI_ACCESS_TOKEN` (required for `/ai-chat`).

## Docker

```bash
docker build -t python-media .
docker run -p 9022:8002 --env-file .env python-media
```

Or use `./build_and_run.sh`.
