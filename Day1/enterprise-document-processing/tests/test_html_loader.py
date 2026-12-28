"""Second Half Task 2 - HTML Parsing and a Unified Loader (+ pptx bonus)."""
import pytest

from app.html_parse import parse_html, parse_html_file
from app.loader import load_document
from tests.conftest import EXAMPLES


def test_html_boilerplate_removed():
    text = parse_html_file(EXAMPLES / "sample.html")
    assert "Leave Policy" in text
    assert "12 days of casual leave" in text
    for boilerplate in ("must be removed", "tracking script", "Copyright",
                        "Human Resources</a>", "Sidebar"):
        assert boilerplate not in text


def test_html_get_text_separator_and_strip():
    text = parse_html("<html><body><nav>menu</nav><p> One </p><p>Two</p>"
                      "<footer>foot</footer></body></html>")
    assert text == "One\nTwo"


@pytest.mark.parametrize(
    "filename,expected_items",
    [
        ("policy.pdf", 12),
        ("handbook.docx", 22),
        ("employees.xlsx", 470),
        ("sample.html", 6),
        ("slides.pptx", 3),  # bonus
    ],
)
def test_load_document_each_type(filename, expected_items):
    items = load_document(EXAMPLES / filename)
    assert len(items) == expected_items
    for item in items:
        assert set(item) == {"text", "source", "page_or_section"}
        assert item["source"] == filename
        assert item["text"].strip()


def test_load_document_pdf_page_numbers():
    items = load_document(EXAMPLES / "policy.pdf")
    assert [item["page_or_section"] for item in items] == list(range(1, 13))
    assert "Leave Policy" in items[2]["text"]


def test_load_document_xlsx_sections_are_sheet_names():
    items = load_document(EXAMPLES / "employees.xlsx")
    sections = {item["page_or_section"] for item in items}
    assert sections == {"Employees", "Leaves"}
    assert items[0]["text"] == "Employee Arun in Sales earns 30000"


def test_load_document_pptx_bonus_slide_text():
    items = load_document(EXAMPLES / "slides.pptx")
    assert items[0]["page_or_section"] == 1
    assert "Quarterly Review" in items[0]["text"]


def test_load_document_unsupported_type_clear_error():
    with pytest.raises(ValueError, match="Unsupported file type '.txt'"):
        load_document(EXAMPLES / "scanned_original.txt")


def test_load_document_missing_file():
    with pytest.raises(FileNotFoundError):
        load_document(EXAMPLES / "no_such_file.pdf")
