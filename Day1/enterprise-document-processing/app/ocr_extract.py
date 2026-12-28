"""First Half Task 2 - Scanned PDF and OCR (pdf2image + pytesseract).

extract_text(pdf) first tries normal PyMuPDF extraction and falls back to
OCR for any page with fewer than 20 characters of text (a scanned page).

OCR path: pdf2image.convert_from_path (needs poppler) renders the page,
then pytesseract.image_to_string (needs the tesseract binary) reads it.
If poppler/pdf2image is unavailable, the page is rendered with PyMuPDF
instead so OCR still works; pdf2image remains the primary path.
Bonus: pass lang="eng+tam" for Tamil/English mixed pages (needs the
tesseract 'tam' language data).
"""
from __future__ import annotations

import difflib
import io
import re
import shutil
from pathlib import Path

import fitz  # PyMuPDF

MIN_TEXT_CHARS = 20  # below this, a page is treated as scanned


class OCRNotAvailableError(RuntimeError):
    """Raised when the tesseract binary needed for OCR is not installed."""


def _render_page_image(pdf_path: Path, page_number: int, dpi: int):
    """Render one PDF page (1-based) to a PIL Image.

    Primary path is pdf2image (poppler); falls back to PyMuPDF rendering
    when poppler is not available.
    """
    try:
        from pdf2image import convert_from_path

        images = convert_from_path(
            str(pdf_path), dpi=dpi, first_page=page_number, last_page=page_number
        )
        if images:
            return images[0]
        raise RuntimeError("pdf2image returned no image")
    except Exception:
        # Poppler missing or pdf2image failed: render with PyMuPDF instead.
        from PIL import Image

        with fitz.open(pdf_path) as doc:
            page = doc[page_number - 1]
            pixmap = page.get_pixmap(dpi=dpi)
        return Image.open(io.BytesIO(pixmap.tobytes("png")))


def ocr_image(image, lang: str = "eng") -> str:
    """Run pytesseract.image_to_string on a PIL image.

    Raises OCRNotAvailableError with install guidance when the tesseract
    binary is missing, instead of crashing with a raw traceback.
    """
    if shutil.which("tesseract") is None:
        raise OCRNotAvailableError(
            "tesseract binary not found. Install it (Windows: UB-Mannheim "
            "Tesseract installer; Ubuntu: sudo apt install tesseract-ocr "
            "tesseract-ocr-tam) and make sure it is on PATH, then retry."
        )
    import pytesseract

    return pytesseract.image_to_string(image, lang=lang).strip()


def extract_text(
    pdf_path: str | Path, lang: str = "eng", dpi: int = 300
) -> list[dict]:
    """Extract text page by page, OCR-ing scanned pages.

    Returns a list of {page, text, method} where method is "text" for
    normal extraction or "ocr" when the OCR fallback was used.
    """
    pdf_path = Path(pdf_path)
    results: list[dict] = []
    with fitz.open(pdf_path) as doc:
        normal_texts = [page.get_text().strip() for page in doc]

    for index, text in enumerate(normal_texts):
        page_number = index + 1
        if len(text) >= MIN_TEXT_CHARS:
            results.append({"page": page_number, "text": text, "method": "text"})
        else:
            image = _render_page_image(pdf_path, page_number, dpi)
            ocr_text = ocr_image(image, lang=lang)
            results.append({"page": page_number, "text": ocr_text, "method": "ocr"})
    return results


def _words(text: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9]+", text.lower())


def word_match_accuracy(original: str, ocr_text: str) -> float:
    """Estimate OCR accuracy by word match (0.0-1.0).

    Uses difflib SequenceMatcher over normalised word lists, so word
    order and missing/extra words both count against the score.
    """
    original_words = _words(original)
    ocr_words = _words(ocr_text)
    if not original_words:
        return 0.0
    return difflib.SequenceMatcher(None, original_words, ocr_words).ratio()
