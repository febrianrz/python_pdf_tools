# syntax=docker/dockerfile:1

# paddlepaddle only ships linux x86_64 wheels (no linux/arm64), so the
# platform is pinned to amd64 here to build reliably from any host, including
# Apple Silicon. On arm64 hosts this builds/runs under QEMU emulation.
# (Uses a custom ARG rather than TARGETPLATFORM, which buildx auto-populates
# from any --platform flag passed to the build and would override this.)
ARG BUILD_PLATFORM=linux/amd64
FROM --platform=$BUILD_PLATFORM python:3.11-slim AS base

# System libs required by:
# - opencv-python / paddlepaddle: libgl1 libglib2.0-0 libsm6 libxext6 libxrender1 libgomp1
# - pdf2image: poppler-utils
# - pytesseract (faktur OCR fallback, lang='ind'/'eng'): tesseract-ocr, tesseract-ocr-ind
# - pyzbar: libzbar0
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender1 \
    libgomp1 \
    curl \
    poppler-utils \
    tesseract-ocr \
    tesseract-ocr-ind \
    libzbar0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps first so this layer is cached unless requirements change.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY main.py ./
RUN mkdir -p /app/temp

# Run as a non-root user. The .paddlex dir is pre-created and owned by
# appuser so that mounting a *fresh* named volume there (see README) picks
# up appuser's ownership instead of defaulting to root.
RUN useradd --create-home --uid 1000 appuser \
    && mkdir -p /home/appuser/.paddlex \
    && chown -R appuser:appuser /app /home/appuser
USER appuser

# PaddleOCR caches its downloaded models here on first run; mount a volume
# at this path in production to avoid re-downloading on every container start.
ENV HOME=/home/appuser
ENV OCR_TEMP_DIR=/app/temp

EXPOSE 8002

HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8002/health || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8002"]
