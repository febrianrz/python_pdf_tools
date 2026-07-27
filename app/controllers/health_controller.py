from fastapi import APIRouter
from fastapi.responses import HTMLResponse, RedirectResponse

router = APIRouter()


@router.get("/health")
def health() -> dict:
    """Health check endpoint"""
    return {"status": "ok"}


@router.get("/", include_in_schema=False)
def root() -> RedirectResponse:
    return RedirectResponse(url="/docs")


@router.get("/docs", include_in_schema=False)
def docs() -> HTMLResponse:
    """Scalar API docs"""
    html = """
    <!DOCTYPE html>
    <html>
      <head>
        <title>PI23 Python Media Service - API Documentation</title>
        <meta charset="utf-8"/>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
          body {
            margin: 0;
            padding: 0;
          }
        </style>
      </head>
      <body>
        <script
          id="api-reference"
          data-url="/openapi.json"
          data-configuration='{"theme": "dark", "layout": "modern"}'
        ></script>
        <script src="/static/scalar.js"></script>
      </body>
    </html>
    """
    return HTMLResponse(content=html)
