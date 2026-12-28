"""Demo: Second Half Task 1 - DOCX and Excel Parsing.

Run from the project root:  python scripts/demo_docx_excel.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.docx_excel import parse_docx, parse_excel

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    docx = parse_docx(ROOT / "examples" / "handbook.docx")  # sample stand-in
    print("Paragraphs with heading style:")
    for paragraph in docx["paragraphs"]:
        if paragraph["style"].lower().startswith("heading"):
            print(f"  [{paragraph['style']}] {paragraph['text']}")
    print(f"\nHeadings found: {len(docx['headings'])} | Tables: {len(docx['tables'])}")
    for index, table in enumerate(docx["tables"], start=1):
        print(f"Table {index} as list of dicts: {table}")

    excel = parse_excel(ROOT / "examples" / "employees.xlsx")  # sample stand-in
    shapes = ", ".join(
        f"{name} {sheet['shape']}" for name, sheet in excel.items()
    )
    print(f"\nSheets: {shapes}")
    print(f"Sample: {excel['Employees']['sentences'][0]!r}")
    print(f"Sample: {excel['Leaves']['sentences'][0]!r}")


if __name__ == "__main__":
    main()
