# Python Media Service

FastAPI service untuk manipulasi PDF dengan PyMuPDF, khususnya untuk menambahkan footnote sambil mempertahankan annotations (signatures, handwriting, etc).

## Setup

### Installation

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Running Locally

```bash
python main.py
```

Service akan berjalan di `http://localhost:8002`

## Endpoints

### POST /add-footnote

Menambahkan footnote ke PDF sambil mempertahankan annotations.

**Request:**
- `file`: PDF file (multipart form)
- `note`: Footnote text (form data)

**Response:**
- PDF file dengan footnote yang sudah ditambahkan

**Example:**
```bash
curl -X POST "http://localhost:8001/add-footnote" \
  -F "file=@input.pdf" \
  -F "note=This is a footnote"
```

### GET /health

Health check endpoint

## Docker

Build dan run dengan Docker:

```bash
docker build -t python-media .
docker run -p 8001:8001 python-media
```

## Integration dengan Laravel

Laravel service akan call Python service untuk add footnote:

```env
PYTHON_MEDIA_SERVICE_URL=http://python-media:8001
```

Ensure Guzzle HTTP client sudah installed di Laravel:
```bash
composer require guzzlehttp/guzzle
```
