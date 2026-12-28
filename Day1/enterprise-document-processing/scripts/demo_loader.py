"""Demo: Second Half Task 2 - HTML Parsing and a Unified Loader (+ pptx bonus).

Tests load_document on one file of each type, measures the time, and
writes reports/loader_results.md.

Run from the project root:  python scripts/demo_loader.py
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.html_parse import parse_html_file
from app.loader import load_document

ROOT = Path(__file__).resolve().parents[1]
FILES = [
    ("PDF", ROOT / "examples" / "policy.pdf"),
    ("DOCX", ROOT / "examples" / "handbook.docx"),
    ("XLSX", ROOT / "examples" / "employees.xlsx"),
    ("HTML", ROOT / "examples" / "sample.html"),
    ("PPTX (bonus)", ROOT / "examples" / "slides.pptx"),
]


def main() -> None:
    print("Clean HTML text (nav/script/footer removed):")
    print(parse_html_file(ROOT / "examples" / "sample.html"))

    rows = []
    print("\nUnified loader results:")
    for label, path in FILES:
        start = time.perf_counter()
        items = load_document(path)
        elapsed = time.perf_counter() - start
        rows.append((label, len(items), elapsed))
        print(f"  {label}: {len(items)} items in {elapsed:.3f} s")
        print(f"    first item: {items[0]}")

    try:
        load_document(ROOT / "examples" / "scanned_original.txt")
    except ValueError as error:
        print(f"\nUnsupported type handled: {error}")

    report_lines = [
        "# Unified Loader Results (Second Half Task 2)",
        "",
        "Sample stand-in files from `examples/`, loaded with "
        "`load_document(path)` returning `{text, source, page_or_section}` items.",
        "",
        "| File type | Items extracted | Time |",
        "| --- | ---: | ---: |",
    ]
    report_lines += [
        f"| {label} | {count} | {elapsed:.3f} s |" for label, count, elapsed in rows
    ]
    report_lines += [
        "",
        "PPTX support is the bonus challenge (python-pptx).",
        "Unsupported types raise a clear `ValueError` naming the supported types.",
        "",
    ]
    (ROOT / "reports" / "loader_results.md").write_text(
        "\n".join(report_lines), encoding="utf-8"
    )
    print("\nWrote reports/loader_results.md")


if __name__ == "__main__":
    main()
