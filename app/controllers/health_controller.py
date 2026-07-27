from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter()


@router.get("/health")
def health() -> dict:
    """Health check endpoint"""
    return {"status": "ok"}


@router.get("/", include_in_schema=False)
def root() -> HTMLResponse:
    """Scalar API docs"""
    html = """
    <!DOCTYPE html>
    <html>
      <head>
        <title>PI23 Python Media Service - API Documentation</title>
        <meta charset="utf-8"/>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <link href="https://fonts.googleapis.com/css?family=Montserrat:300,400,700|Roboto:300,400,700" rel="stylesheet">
        <style>
          body {
            margin: 0;
            padding: 0;
          }
        </style>
      </head>
      <body>
        <scalar-api-reference
          title="PI23 Python Media Service"
          url="./openapi.json"
          layout="modern"
          theme="dark"
        />
        <script src="https://cdn.jsdelivr.net/npm/@scalar/api-reference"></script>
      </body>
    </html>
    """
    return HTMLResponse(content=html)
