from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import FileResponse, HTMLResponse
import fitz  # PyMuPDF
import io
import os
import json
from pathlib import Path

app = FastAPI(
    title="PDF Media Service",
    description="Service untuk manipulasi PDF dengan PyMuPDF - menambahkan footnote sambil preserve annotations",
    version="1.0.0"
)

@app.post("/add-footnote")
async def add_footnote(
    file: UploadFile = File(...),
    note: str = Form(...),
    position: str = Form(default="bottom_left"),
    align: str = Form(default="left")
):
    """
    Add footnote to PDF while preserving annotations.

    Args:
        file: PDF file to process
        note: Footnote text to add
        position: Footnote position - bottom_left (default), bottom_right, top_left, top_right
        align: Text alignment - left (default), right, center, justify

    Returns:
        PDF file with footnote added
    """
    try:
        # Read uploaded file
        content = await file.read()
        pdf_bytes = io.BytesIO(content)

        # Open PDF with PyMuPDF
        pdf_document = fitz.open(stream=pdf_bytes, filetype="pdf")
        page_count = len(pdf_document)

        # Create footnote text for display
        truncated_note = note[:80] + ("..." if len(note) > 80 else "")

        debug_pages = []

        # Process each page - add watermark/overlay at bottom
        for page_num in range(page_count):
            page = pdf_document[page_num]
            rect = page.rect
            mb = page.mediabox

            debug_pages.append({
                "page": page_num,
                "rotation": page.rotation,
                "rect": [round(rect.x0,1), round(rect.y0,1), round(rect.x1,1), round(rect.y1,1)],
                "mediabox": [round(mb.x0,1), round(mb.y0,1), round(mb.x1,1), round(mb.y1,1)],
            })

            page_width = rect.width
            page_height = rect.height

            if position == "bottom_left":
                x, y = 20, page_height - 30
            elif position == "bottom_right":
                x, y = page_width - 150, page_height - 30
            elif position == "top_left":
                x, y = 20, 50
            elif position == "top_right":
                x, y = page_width - 150, 50
            else:
                x, y = 20, page_height - 30

            page.insert_text(
                fitz.Point(x, y),
                truncated_note,
                fontsize=8,
                color=(0.054, 0.212, 0.357),
                fontname="Courier",
                overlay=False
            )

        # Save to bytes - garbage=4 ensures all page changes are included
        output_bytes = io.BytesIO(pdf_document.tobytes(garbage=4, deflate=True))
        pdf_document.close()

        # Reset position to beginning
        output_bytes.seek(0)

        # Return file as streaming response
        from fastapi.responses import StreamingResponse
        return StreamingResponse(
            iter([output_bytes.getvalue()]),
            media_type="application/pdf",
            headers={
                "Content-Disposition": "attachment; filename=output.pdf",
                "X-Page-Debug": json.dumps(debug_pages),
            }
        )

    except Exception as e:
        return {"status": False, "message": f"Error processing PDF: {str(e)}"}

@app.post("/page-info")
async def page_info(file: UploadFile = File(...)):
    """Return page metadata for debugging: rotation, rect, mediabox per page."""
    content = await file.read()
    doc = fitz.open(stream=io.BytesIO(content), filetype="pdf")
    pages = []
    for i, page in enumerate(doc):
        rect = page.rect
        mb = page.mediabox
        pages.append({
            "page": i,
            "rotation": page.rotation,
            "rect": {"x0": round(rect.x0,1), "y0": round(rect.y0,1), "x1": round(rect.x1,1), "y1": round(rect.y1,1), "w": round(rect.width,1), "h": round(rect.height,1)},
            "mediabox": {"x0": round(mb.x0,1), "y0": round(mb.y0,1), "x1": round(mb.x1,1), "y1": round(mb.y1,1)},
        })
    doc.close()
    return {"page_count": len(pages), "pages": pages}


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "ok"}

@app.get("/", include_in_schema=False)
async def root():
    """Scalar API docs"""
    html = """
    <!DOCTYPE html>
    <html>
      <head>
        <title>PDF Media Service - API Documentation</title>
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
          title="PDF Media Service"
          url="./openapi.json"
          layout="modern"
          theme="dark"
        />
        <script src="https://cdn.jsdelivr.net/npm/@scalar/api-reference"></script>
      </body>
    </html>
    """
    return HTMLResponse(content=html)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
