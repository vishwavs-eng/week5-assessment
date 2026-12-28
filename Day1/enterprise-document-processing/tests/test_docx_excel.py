"""Second Half Task 1 - DOCX and Excel Parsing."""
from app.docx_excel import parse_docx, parse_excel, row_to_sentence
from tests.conftest import EXAMPLES


def test_docx_headings_and_tables_count():
    parsed = parse_docx(EXAMPLES / "handbook.docx")
    assert len(parsed["headings"]) == 8
    assert len(parsed["tables"]) == 2
    assert "Leave Policy" in parsed["headings"]


def test_docx_paragraphs_carry_heading_style():
    parsed = parse_docx(EXAMPLES / "handbook.docx")
    styled = {p["text"]: p["style"] for p in parsed["paragraphs"]}
    assert styled["Leave Policy"] == "Heading 1"
    assert styled["Casual Leave"] == "Heading 2"


def test_docx_tables_as_list_of_dicts():
    parsed = parse_docx(EXAMPLES / "handbook.docx")
    assert parsed["tables"][0][0] == {
        "Department": "Sales", "Head": "Priya", "Location": "Chennai",
    }


def test_docx_merged_header_cell_handled():
    parsed = parse_docx(EXAMPLES / "handbook.docx")
    # Merged "Leave Type" header spans two columns; text kept once.
    assert parsed["tables"][1][0]["Leave Type"] == "Casual Leave"
    assert parsed["tables"][1][0]["Days per Year"] == "12"


def test_excel_sheet_names_and_shapes():
    parsed = parse_excel(EXAMPLES / "employees.xlsx")
    assert parsed["Employees"]["shape"] == (120, 5)
    assert parsed["Leaves"]["shape"] == (350, 4)


def test_excel_sample_sentence_exact():
    parsed = parse_excel(EXAMPLES / "employees.xlsx")
    assert parsed["Employees"]["sentences"][0] == "Employee Arun in Sales earns 30000"
    assert len(parsed["Employees"]["sentences"]) == 120
    assert len(parsed["Leaves"]["sentences"]) == 350


def test_row_to_sentence_empty_and_merged_cells_safe():
    # Empty (NaN) cells are skipped, never printed as 'nan'.
    sentence = row_to_sentence(
        "Employees",
        {"Name": "Arun", "Department": "Sales", "Salary": 30000.0,
         "City": float("nan"), "Email": None},
    )
    assert sentence == "Employee Arun in Sales earns 30000"
    generic = row_to_sentence("Other", {"A": "x", "B": float("nan")})
    assert generic == "A: x"


def test_excel_sentences_have_no_nan():
    parsed = parse_excel(EXAMPLES / "employees.xlsx")
    for sheet in parsed.values():
        assert all(": nan" not in s.lower() and not s.lower().endswith(" nan")
                   for s in sheet["sentences"])
