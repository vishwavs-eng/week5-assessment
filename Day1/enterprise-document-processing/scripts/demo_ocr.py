"""Demo: First Half Task 2 - Scanned PDF and OCR (+ eng+tam bonus).

Compares normal extraction vs OCR on the scanned sample and writes
reports/ocr_comparison.md with the actual measured word-match accuracy.

Run from the project root:  python scripts/demo_ocr.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import fitz

from app.ocr_extract import OCRNotAvailableError, extract_text, word_match_accuracy

ROOT = Path(__file__).resolve().parents[1]
SCANNED = ROOT / "examples" / "scanned.pdf"  # sample stand-in scanned document
ORIGINAL = (ROOT / "examples" / "scanned_original.txt").read_text(encoding="utf-8").strip()

FAILURE_REASONS = """\
## Why OCR can fail, and how to improve it

1. **Low resolution / blurry scans** - small or blurred characters are
   misread (for example `rn` read as `m`). Improve by scanning at
   300 DPI or higher and rendering pages at a higher DPI before OCR.
2. **Skewed or rotated pages** - tilted text breaks line detection.
   Improve with deskewing/rotation correction and by cropping borders
   and noise before running OCR.
3. **Wrong language data** - Tamil text read with only `eng` data comes
   out as garbage. Improve by installing the right language packs and
   passing them, for example `lang="eng+tam"` for Tamil/English pages.
   Low contrast and shadows also hurt; thresholding/binarisation helps.
"""


def main() -> None:
    with fitz.open(SCANNED) as doc:
        normal_text = doc[0].get_text().strip()
    print(f"Normal extraction of scanned page 1: {len(normal_text)} characters "
          f"(< 20, so OCR fallback triggers)")

    try:
        pages = extract_text(SCANNED, lang="eng")
        mixed_pages = extract_text(SCANNED, lang="eng+tam")  # bonus
    except OCRNotAvailableError as error:
        print(f"\nOCR NOT RUN: {error}")
        report = (
            "# OCR Comparison (First Half Task 2)\n\n"
            "**OCR was not run in this environment** because the tesseract "
            "binary is missing, so no accuracy number is claimed. Install "
            "tesseract (and poppler) and re-run `python scripts/demo_ocr.py`.\n\n"
            f"Normal extraction of scanned page 1 returned "
            f"{len(normal_text)} characters, which correctly triggers the "
            f"OCR fallback.\n\n" + FAILURE_REASONS
        )
        (ROOT / "reports" / "ocr_comparison.md").write_text(report, encoding="utf-8")
        print("Wrote reports/ocr_comparison.md (marked not run)")
        return

    ocr_text = pages[0]["text"]
    accuracy = word_match_accuracy(ORIGINAL, ocr_text)
    print(f"\nOCR method used: {pages[0]['method']}")
    print("\n--- OCR text (page 1) ---")
    print(ocr_text)
    print(f"\nWord-match accuracy vs original: {accuracy:.1%}")

    print("\n--- Bonus lang=\"eng+tam\" (page 2, Tamil/English mixed) ---")
    print(mixed_pages[1]["text"])

    report = f"""# OCR Comparison (First Half Task 2)

Sample stand-in scanned PDF: `examples/scanned.pdf` (image-only pages,
no text layer). Page 1 compared against the known original text in
`examples/scanned_original.txt`.

## Normal extraction (PyMuPDF)

{len(normal_text)} characters - the page has no text layer, so
`extract_text` falls back to OCR (page has fewer than 20 characters).

## Original text

```text
{ORIGINAL}
```

## OCR text (pdf2image + pytesseract, lang="eng", 300 DPI)

```text
{ocr_text}
```

## Accuracy

Word-match accuracy (difflib over normalised words): **{accuracy:.1%}**

## Bonus: Tamil/English mixed page (lang="eng+tam")

```text
{mixed_pages[1]["text"]}
```

{FAILURE_REASONS}"""
    (ROOT / "reports" / "ocr_comparison.md").write_text(report, encoding="utf-8")
    print("\nWrote reports/ocr_comparison.md")


if __name__ == "__main__":
    main()
