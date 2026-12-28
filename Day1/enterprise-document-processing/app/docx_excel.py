"""Second Half Task 1 - DOCX and Excel Parsing.

DOCX: python-docx paragraphs with heading styles, every table cell read
via table.cell(r, c).text, tables converted to a list of dictionaries.
Excel: pandas.read_excel(sheet_name=None), sheet names + shapes, every
row converted to a RAG-friendly text sentence. Empty and merged cells
are handled safely (merged secondary cells read as NaN and are skipped).
"""
from __future__ import annotations

import math
from pathlib import Path

import pandas as pd
from docx import Document


def _is_empty(value) -> bool:
    if value is None:
        return True
    if isinstance(value, float) and math.isnan(value):
        return True
    return str(value).strip() == "" or str(value).strip().lower() == "nan"


def _clean(value):
    """Normalise a cell value: whole floats become ints (30000.0 -> 30000)."""
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return value


# ---------------------------------------------------------------- DOCX

def parse_docx(docx_path: str | Path) -> dict:
    """Parse a Word file.

    Returns {paragraphs: [{text, style}], headings: [text, ...],
    tables: [[{header: value, ...}, ...], ...]}.
    """
    document = Document(str(docx_path))

    paragraphs = [
        {"text": p.text.strip(), "style": p.style.name}
        for p in document.paragraphs
        if p.text.strip()
    ]
    headings = [
        p["text"] for p in paragraphs if p["style"].lower().startswith("heading")
    ]

    tables: list[list[dict]] = []
    for table in document.tables:
        rows: list[list[str]] = []
        for r in range(len(table.rows)):
            row: list[str] = []
            seen_cells: set[int] = set()
            for c in range(len(table.columns)):
                cell = table.cell(r, c)
                # Merged cells share one underlying <w:tc>; python-docx
                # repeats its text for every covered position. Keep the
                # text once and blank the repeats so dicts stay clean.
                if id(cell._tc) in seen_cells:
                    row.append("")
                else:
                    seen_cells.add(id(cell._tc))
                    row.append(cell.text.strip())
            rows.append(row)

        if not rows:
            tables.append([])
            continue
        headers = [h if h else f"column_{i + 1}" for i, h in enumerate(rows[0])]
        tables.append(
            [dict(zip(headers, row)) for row in rows[1:] if any(row)]
        )

    return {"paragraphs": paragraphs, "headings": headings, "tables": tables}


# ---------------------------------------------------------------- Excel

def row_to_sentence(sheet_name: str, row: dict) -> str:
    """Convert one Excel row (dict) into a RAG-friendly text sentence."""
    clean = {k: _clean(v) for k, v in row.items() if not _is_empty(v)}

    if sheet_name == "Employees" and {"Name", "Department", "Salary"} <= clean.keys():
        # Exact sample shape from the task sheet:
        # 'Employee Arun in Sales earns 30000'
        return (
            f"Employee {clean['Name']} in {clean['Department']} "
            f"earns {clean['Salary']}"
        )

    if sheet_name == "Leaves" and {"Name", "LeaveType", "Days"} <= clean.keys():
        sentence = f"{clean['Name']} took {clean['Days']} days of {clean['LeaveType']} leave"
        if "Status" in clean:
            sentence += f" ({clean['Status']})"
        return sentence

    return "; ".join(f"{k}: {v}" for k, v in clean.items())


def parse_excel(xlsx_path: str | Path) -> dict:
    """Parse every sheet of an Excel file with pandas.

    Returns {sheet_name: {shape: (rows, cols), columns: [...],
    sentences: [row sentence, ...]}}.
    """
    sheets = pd.read_excel(str(xlsx_path), sheet_name=None)
    result: dict = {}
    for sheet_name, frame in sheets.items():
        sentences = [
            row_to_sentence(sheet_name, row)
            for row in frame.to_dict(orient="records")
        ]
        result[sheet_name] = {
            "shape": frame.shape,
            "columns": list(frame.columns),
            "sentences": sentences,
        }
    return result
