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


def _display_rect_to_content_rect(rect, rotation, mediabox):
    """
    Convert a rect given in page.rect (rotated/display) coordinates into raw
    content-stream (mediabox) coordinates.

    PyMuPDF's insert_textbox silently drops text placed beyond the mediabox's
    own height on pages rotated 90/270 (a MuPDF quirk where display Y is not
    correctly re-mapped for insertion). The reliable workaround is to insert
    with the page's rotation temporarily reset to 0 - which requires giving
    coordinates in the page's raw, unrotated space instead.
    """
    W, H = mediabox.width, mediabox.height
    rotation = rotation % 360

    def inv(x, y):
        if rotation == 90:
            return y, H - x
        elif rotation == 180:
            return W - x, H - y
        elif rotation == 270:
            return W - y, x
        return x, y

    x0, y0 = inv(rect.x0, rect.y0)
    x1, y1 = inv(rect.x1, rect.y1)
    return fitz.Rect(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))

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

        align_map = {
            "left": fitz.TEXT_ALIGN_LEFT,
            "right": fitz.TEXT_ALIGN_RIGHT,
            "center": fitz.TEXT_ALIGN_CENTER,
            "justify": fitz.TEXT_ALIGN_JUSTIFY,
        }
        text_align = align_map.get(align, fitz.TEXT_ALIGN_LEFT)

        margin = 20
        fontsize = 8
        line_height = fontsize * 1.2

        debug_pages = []

        # Process each page - add watermark/overlay at bottom
        for page_num in range(page_count):
            page = pdf_document[page_num]

            # Some PDFs (e.g. already processed by earlier versions of this
            # service, or produced by certain tools) leave an unbalanced
            # graphics state - a leftover clip path from the original content
            # stream can silently clip newly overlaid text to nothing even
            # though it's still present in the file. Normalize before inserting.
            page.clean_contents()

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

            # Skip pages that already contain this exact note (e.g. the
            # service already ran on this file) to avoid stacking duplicates.
            normalized_note = " ".join(note.split())
            existing_text = " ".join(page.get_text().split())
            if normalized_note in existing_text:
                debug_pages[-1]["footnote"] = "skipped_existing"
                continue

            # Size the footnote box to fit the whole note, wrapping instead of truncating
            available_width = page_width - 2 * margin
            char_width = fitz.get_text_length("M", fontname="Courier", fontsize=fontsize)
            chars_per_line = max(1, int(available_width / char_width))
            num_lines = max(1, -(-len(note) // chars_per_line))  # ceil division
            box_height = line_height * num_lines + 4

            if position in ("top_left", "top_right"):
                note_rect = fitz.Rect(margin, 40, page_width - margin, 40 + box_height)
            else:  # bottom_left, bottom_right, and any other value
                note_rect = fitz.Rect(margin, page_height - box_height - 10, page_width - margin, page_height - 10)

            debug_pages[-1]["footnote"] = "added"

            page_rotation = page.rotation
            if page_rotation == 0:
                page.insert_textbox(
                    note_rect,
                    note,
                    fontsize=fontsize,
                    color=(0.054, 0.212, 0.357),
                    fontname="Courier",
                    align=text_align,
                    overlay=True
                )
            else:
                # Work around PyMuPDF dropping text on rotated pages: insert in
                # raw content coordinates with rotation reset, then restore it.
                content_rect = _display_rect_to_content_rect(note_rect, page_rotation, mb)
                page.set_rotation(0)
                page.insert_textbox(
                    content_rect,
                    note,
                    fontsize=fontsize,
                    color=(0.054, 0.212, 0.357),
                    fontname="Courier",
                    align=text_align,
                    rotate=page_rotation,
                    overlay=True
                )
                page.set_rotation(page_rotation)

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
