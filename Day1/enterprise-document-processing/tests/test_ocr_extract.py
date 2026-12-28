"""First Half Task 2 - Scanned PDF and OCR (+ eng+tam bonus)."""
import shutil

import fitz
import pytest

import app.ocr_extract as ocr
from app.ocr_extract import (
    OCRNotAvailableError,
    extract_text,
    ocr_image,
    word_match_accuracy,
)
from tests.conftest import EXAMPLES

SCANNED = EXAMPLES / "scanned.pdf"
POLICY = EXAMPLES / "policy.pdf"
ORIGINAL = (EXAMPLES / "scanned_original.txt").read_text(encoding="utf-8").strip()
HAS_TESSERACT = shutil.which("tesseract") is not None


def test_scanned_pdf_has_no_text_layer():
    with fitz.open(SCANNED) as doc:
        assert len(doc) == 2
        for page in doc:
            assert len(page.get_text().strip()) < 20


def test_digital_pdf_uses_normal_extraction_not_ocr():
    pages = extract_text(POLICY)
    assert len(pages) == 12
    assert all(page["method"] == "text" for page in pages)
    assert "Leave Policy" in pages[2]["text"]


def test_ocr_fallback_triggered_for_scanned_pages(monkeypatch):
    calls = []

    def fake_ocr(image, lang="eng"):
        calls.append(lang)
        return "mocked ocr text"

    monkeypatch.setattr(ocr, "ocr_image", fake_ocr)
    pages = extract_text(SCANNED)
    assert [page["method"] for page in pages] == ["ocr", "ocr"]
    assert all(page["text"] == "mocked ocr text" for page in pages)
    assert calls == ["eng", "eng"]


def test_bonus_lang_eng_tam_passed_to_tesseract(monkeypatch):
    calls = []
    monkeypatch.setattr(
        ocr, "ocr_image",
        lambda image, lang="eng": calls.append(lang) or "mixed text",
    )
    extract_text(SCANNED, lang="eng+tam")
    assert calls == ["eng+tam", "eng+tam"]


def test_missing_tesseract_gives_clear_error(monkeypatch):
    monkeypatch.setattr(ocr.shutil, "which", lambda name: None)
    with pytest.raises(OCRNotAvailableError, match="tesseract"):
        ocr_image(object())


def test_word_match_accuracy():
    assert word_match_accuracy("the office is closed", "the office is closed") == 1.0
    assert word_match_accuracy("the office is closed", "") == 0.0
    partial = word_match_accuracy("the office is closed today", "the office is open today")
    assert 0.5 < partial < 1.0


@pytest.mark.skipif(not HAS_TESSERACT, reason="tesseract binary not installed")
def test_real_ocr_accuracy_on_scanned_page():
    pages = extract_text(SCANNED, lang="eng")
    assert pages[0]["method"] == "ocr"
    assert "Office Notice" in pages[0]["text"]
    assert word_match_accuracy(ORIGINAL, pages[0]["text"]) > 0.85


@pytest.mark.skipif(not HAS_TESSERACT, reason="tesseract binary not installed")
def test_real_ocr_tamil_english_mixed_page_bonus():
    pages = extract_text(SCANNED, lang="eng+tam")
    assert "Welcome to the Chennai office" in pages[1]["text"]
    # Tamil greeting recognised by the tam language data.
    assert "வணக்கம்" in pages[1]["text"]
