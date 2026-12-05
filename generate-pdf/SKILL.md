---
name: generate-pdf
description: Generate and visually verify PDFs in Python with PyMuPDF. Use for new documents or template-based output when a project supplies the content and layout.
---

# Generate a PDF

Use the calling project's instructions for content, page size, typography, filenames, and output location. Reuse its generator when one exists.

## Python setup

Use the project's Python 3 environment and dependency manifest when available. The PDF package is `PyMuPDF` on pip and `pymupdf` in Python. Check the interpreter that will run the generator with `python -c "import pymupdf; print(pymupdf.VersionBind)"`.

For a new environment on Windows, run these commands from the project root. Python 3.12 is a tested choice.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install PyMuPDF
```

On macOS or Linux, use `python3 -m venv .venv` and `.venv/bin/python -m pip install PyMuPDF`. Run the generator and its checks with that same environment's Python. PyMuPDF handles writing, text extraction, link inspection, and rendering. Install `pypdf` as well if the project's existing verifier imports it.

## Build the document

For a new PDF, open an empty document and add pages. Coordinates use points (72 per inch) measured from the top left. For example, given a project-selected page size and destination:

```python
import pymupdf

def write_pdf(output_path, title, width_pt, height_pt):
    with pymupdf.open() as document:
        page = document.new_page(width=width_pt, height=height_pt)
        page.insert_text((36, 48), title, fontname="hebo", fontsize=16)
        document.save(output_path)
```

For template-based work, open the source PDF, inspect its page rectangles, text spans, fonts, and links, and save the result to a separate output path. When replacing text, remove the original text in the intended region before drawing the replacement so extraction also reflects the edit.

Measure labels with the actual font and size. `insert_text` places text on a baseline. Use `insert_textbox` for bounded paragraphs and check its return value. A negative value means the text did not fit and was omitted. Wrap, enlarge the box, or continue on another page. Embed a font that covers the input characters when the built-in fonts are insufficient.

## Verify the saved PDF

Reopen the output with `pymupdf.open(output_path)`. Check page count and dimensions against the requested layout. For text documents, compare `page.get_text()` with the expected content, including the last line after a page break. For linked documents, inspect `page.get_links()` for the intended destinations and clickable rectangles.

Render every page to the project's scratch directory with `page.get_pixmap(dpi=144).save(preview_path)`, using a distinct PNG path per page. Inspect the previews for clipping, missing glyphs, overlaps, and misplaced page breaks. After any correction, regenerate and check the saved output again.
