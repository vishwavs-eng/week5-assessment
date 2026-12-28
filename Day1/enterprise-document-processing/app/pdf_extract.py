"""First Half Task 1 - Digital PDF Extraction with PyMuPDF (fitz).

Extracts text page by page, layout blocks, and headings detected by font
size. Each page can be saved as JSON: {source, page, text, headings}.
Extraction time is reported per page and in total.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import fitz  # PyMuPDF

# Spans at or above this font size are treated as headings.
HEADING_MIN_FONT_SIZE = 14.0


def get_blocks(pdf_path: str | Path, page_number: int = 1) -> list[str]:
    """Return the layout-block texts of one page (1-based) via get_text("blocks")."""
    with fitz.open(pdf_path) as doc:
        page = doc[page_number - 1]
        blocks = page.get_text("blocks")
    # Each block is (x0, y0, x1, y1, text, block_no, block_type); type 0 = text.
    return [b[4].strip() for b in blocks if b[6] == 0 and b[4].strip()]


def detect_headings(page: "fitz.Page", min_font_size: float = HEADING_MIN_FONT_SIZE) -> list[str]:
    """Detect headings on a page by font size using get_text("dict")."""
    headings: list[str] = []
    data = page.get_text("dict")
    for block in data["blocks"]:
        if block.get("type") != 0:
            continue
        for line in block["lines"]:
            line_text = "".join(span["text"] for span in line["spans"]).strip()
            if not line_text:
                continue
            max_size = max(span["size"] for span in line["spans"])
            if max_size >= min_font_size and line_text not in headings:
                headings.append(line_text)
    return headings


def extract_pdf(pdf_path: str | Path, output_dir: str | Path | None = None) -> dict:
    """Extract every page of a digital PDF.

    Returns {source, page_count, pages, headings, per_page_seconds,
    total_seconds} where headings is a list of (heading, page) tuples.
    When output_dir is given, each page is saved as page_<n>.json with
    {source, page, text, headings}.
    """
    pdf_path = Path(pdf_path)
    pages: list[dict] = []
    headings: list[tuple[str, int]] = []
    per_page_seconds: list[float] = []

    total_start = time.perf_counter()
    with fitz.open(pdf_path) as doc:
        for index, page in enumerate(doc):
            page_start = time.perf_counter()
            text = page.get_text().strip()
            page_headings = detect_headings(page)
            per_page_seconds.append(time.perf_counter() - page_start)

            page_data = {
                "source": pdf_path.name,
                "page": index + 1,
                "text": text,
                "headings": page_headings,
            }
            pages.append(page_data)
            headings.extend((h, index + 1) for h in page_headings)

            if output_dir is not None:
                out = Path(output_dir)
                out.mkdir(parents=True, exist_ok=True)
                (out / f"page_{index + 1}.json").write_text(
                    json.dumps(page_data, indent=2, ensure_ascii=False),
                    encoding="utf-8",
                )
    total_seconds = time.perf_counter() - total_start

    return {
        "source": pdf_path.name,
        "page_count": len(pages),
        "pages": pages,
        "headings": headings,
        "per_page_seconds": per_page_seconds,
        "total_seconds": total_seconds,
    }
