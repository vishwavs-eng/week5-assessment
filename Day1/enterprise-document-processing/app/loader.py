"""Second Half Task 2 - Unified Loader.

load_document(path) detects the extension (pdf, docx, xlsx, html, plus
bonus pptx) and returns a list of {text, source, page_or_section} items
ready for chunking/embedding in a RAG pipeline. Unsupported types raise
a clear ValueError.
"""
from __future__ import annotations

from pathlib import Path

from app.docx_excel import parse_docx, parse_excel
from app.html_parse import parse_html_file
from app.ocr_extract import extract_text as extract_pdf_text

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".xlsx", ".html", ".htm", ".pptx"}


def _item(text: str, source: str, page_or_section) -> dict:
    return {"text": text, "source": source, "page_or_section": page_or_section}


def _load_pdf(path: Path) -> list[dict]:
    # extract_text falls back to OCR for scanned pages (<20 chars).
    return [
        _item(page["text"], path.name, page["page"])
        for page in extract_pdf_text(path)
        if page["text"]
    ]


def _load_docx(path: Path) -> list[dict]:
    parsed = parse_docx(path)
    items: list[dict] = []
    current_section = "Introduction"
    for paragraph in parsed["paragraphs"]:
        if paragraph["style"].lower().startswith("heading"):
            current_section = paragraph["text"]
        items.append(_item(paragraph["text"], path.name, current_section))
    for table_index, table in enumerate(parsed["tables"], start=1):
        for row in table:
            text = "; ".join(f"{k}: {v}" for k, v in row.items() if v)
            if text:
                items.append(_item(text, path.name, f"Table {table_index}"))
    return items


def _load_xlsx(path: Path) -> list[dict]:
    items: list[dict] = []
    for sheet_name, sheet in parse_excel(path).items():
        items.extend(
            _item(sentence, path.name, sheet_name)
            for sentence in sheet["sentences"]
            if sentence
        )
    return items


def _load_html(path: Path) -> list[dict]:
    text = parse_html_file(path)
    return [
        _item(line, path.name, "body")
        for line in text.splitlines()
        if line.strip()
    ]


def _load_pptx(path: Path) -> list[dict]:
    """Bonus: .pptx support using python-pptx (one item per slide)."""
    from pptx import Presentation

    presentation = Presentation(str(path))
    items: list[dict] = []
    for index, slide in enumerate(presentation.slides, start=1):
        texts = [
            shape.text.strip()
            for shape in slide.shapes
            if getattr(shape, "has_text_frame", False) and shape.text.strip()
        ]
        if texts:
            items.append(_item("\n".join(texts), path.name, index))
    return items


_LOADERS = {
    ".pdf": _load_pdf,
    ".docx": _load_docx,
    ".xlsx": _load_xlsx,
    ".html": _load_html,
    ".htm": _load_html,
    ".pptx": _load_pptx,  # bonus
}


def load_document(path: str | Path) -> list[dict]:
    """Load any supported document as [{text, source, page_or_section}]."""
    path = Path(path)
    extension = path.suffix.lower()
    if extension not in _LOADERS:
        supported = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        raise ValueError(
            f"Unsupported file type '{extension or '(none)'}' for {path.name}. "
            f"Supported types: {supported}."
        )
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    return _LOADERS[extension](path)
