# Week 5 Day 1 — RAG + Enterprise Data

Enterprise document processing: digital PDFs (PyMuPDF), scanned PDFs
(pdf2image + pytesseract OCR), Word (python-docx), Excel (pandas) and
HTML (BeautifulSoup), behind one unified loader that returns
`{text, source, page_or_section}` items ready for a RAG pipeline.

> **Sample files are stand-ins.** No source files were provided with the
> assignment, so `examples/` contains generated samples with known
> content (see `examples/generate_samples.py`). Swap in real documents
> with the same shapes before submitting results as your own run.

## Tasks

| Task | Code | Demo |
| --- | --- | --- |
| First Half Task 1 — Digital PDF Extraction | `app/pdf_extract.py` | `scripts/demo_pdf_extraction.py` |
| First Half Task 2 — Scanned PDF and OCR | `app/ocr_extract.py` | `scripts/demo_ocr.py` |
| Second Half Task 1 — DOCX and Excel Parsing | `app/docx_excel.py` | `scripts/demo_docx_excel.py` |
| Second Half Task 2 — HTML Parsing and a Unified Loader | `app/html_parse.py`, `app/loader.py` | `scripts/demo_loader.py` |

Bonuses included: OCR with `lang="eng+tam"` on a Tamil/English mixed
page, and `.pptx` support in the unified loader (python-pptx).

## Setup (Python 3.12)

```powershell
py -3.12 -m venv .venv312
.\.venv312\Scripts\python.exe -m pip install -r requirements-dev.txt
```

OCR also needs two system tools (not pip packages):

- **Poppler** (for pdf2image): download the Windows build from
  <https://github.com/oschwartz10612/poppler-windows/releases>, unzip,
  and add its `bin` folder to PATH. If poppler is missing, the code
  falls back to rendering pages with PyMuPDF, so OCR still works.
- **Tesseract** (for pytesseract): install from
  <https://github.com/UB-Mannheim/tesseract/wiki> and add it to PATH.
  For the Tamil bonus, tick the Tamil language data during install.
  Without tesseract, OCR raises a clear error instead of crashing;
  the other three tasks work without it.

Ubuntu/Debian: `sudo apt install poppler-utils tesseract-ocr tesseract-ocr-tam`

## Run

```powershell
.\.venv312\Scripts\python.exe examples\generate_samples.py
.\.venv312\Scripts\python.exe scripts\demo_pdf_extraction.py
.\.venv312\Scripts\python.exe scripts\demo_ocr.py
.\.venv312\Scripts\python.exe scripts\demo_docx_excel.py
.\.venv312\Scripts\python.exe scripts\demo_loader.py
.\.venv312\Scripts\python.exe -m pytest
```

Expected demo output (times vary by machine):

```text
Pages: 12 | Time: 0.016 s
Headings: [('Company Policy Handbook', 1), ('Introduction', 2), ('Leave Policy', 3), ..., ('Attendance', 5), ...]

Headings found: 8 | Tables: 2
Sheets: Employees (120, 5), Leaves (350, 4)
Sample: 'Employee Arun in Sales earns 30000'
```

Reports written by the demos:

- `reports/ocr_comparison.md` — normal extraction vs OCR text,
  word-match accuracy, 3 OCR failure reasons + improvements.
- `reports/loader_results.md` — File type | Items extracted | Time.

Per-page PDF JSON (`{source, page, text, headings}`) is written to
`output/` by the first demo (gitignored, regenerable).

## Design notes

- Heading detection: spans with font size >= 14 in `get_text("dict")`.
- OCR fallback: a page with fewer than 20 extracted characters is
  treated as scanned and sent to OCR at 300 DPI.
- Merged DOCX cells: text is kept once, repeats blanked. Merged/empty
  Excel cells read as NaN and are skipped in row sentences.
- HTML boilerplate removed before extraction: nav, script, footer,
  header, aside, style. `parse_html_url(url)` fetches a live page with
  requests; the demo runs offline on `examples/sample.html`.
- Unsupported loader types raise a clear `ValueError`.

## GitHub upload

Put this project in a new `Week5` folder in the week4-assessment repo
and stage only that folder, so older files stay untouched:

```powershell
git add Week5
git commit -m "Add Week5 Day1 enterprise document processing"
git push
```

Never commit `.env` files or keys; `.gitignore` already covers them.
