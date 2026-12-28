"""Demo: First Half Task 1 - Digital PDF Extraction.

Run from the project root:  python scripts/demo_pdf_extraction.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.pdf_extract import extract_pdf, get_blocks

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / "examples" / "policy.pdf"  # sample stand-in policy document


def main() -> None:
    print("First 3 layout blocks of page 1:")
    for block in get_blocks(POLICY, page_number=1)[:3]:
        print("-", block.replace("\n", " "))

    result = extract_pdf(POLICY, output_dir=ROOT / "output")
    print(f"\nPages: {result['page_count']} | Time: {result['total_seconds']:.3f} s")
    print("Headings:", result["headings"])
    print("\nExtraction time per page:")
    for page, seconds in enumerate(result["per_page_seconds"], start=1):
        print(f"  page {page}: {seconds * 1000:.2f} ms")
    print(f"\nPer-page JSON saved to {ROOT / 'output'}")


if __name__ == "__main__":
    main()
