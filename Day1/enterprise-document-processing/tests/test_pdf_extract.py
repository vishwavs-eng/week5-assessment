"""First Half Task 1 - Digital PDF Extraction."""
import json

from app.pdf_extract import extract_pdf, get_blocks
from tests.conftest import EXAMPLES

POLICY = EXAMPLES / "policy.pdf"


def test_policy_has_12_pages():
    result = extract_pdf(POLICY)
    assert result["page_count"] == 12


def test_first_three_blocks_of_page_1():
    blocks = get_blocks(POLICY, page_number=1)
    assert len(blocks) >= 3
    assert blocks[0] == "Company Policy Handbook"
    assert "Welcome to the company policy handbook" in blocks[1]


def test_headings_detected_by_font_size():
    result = extract_pdf(POLICY)
    assert ("Leave Policy", 3) in result["headings"]
    assert ("Attendance", 5) in result["headings"]
    assert len(result["headings"]) == 12


def test_per_page_json_saved(tmp_path):
    extract_pdf(POLICY, output_dir=tmp_path)
    saved = sorted(tmp_path.glob("page_*.json"))
    assert len(saved) == 12
    page3 = json.loads((tmp_path / "page_3.json").read_text(encoding="utf-8"))
    assert set(page3) == {"source", "page", "text", "headings"}
    assert page3["source"] == "policy.pdf"
    assert page3["page"] == 3
    assert page3["headings"] == ["Leave Policy"]
    assert "12 days of casual leave" in page3["text"]


def test_extraction_time_reported():
    result = extract_pdf(POLICY)
    assert len(result["per_page_seconds"]) == 12
    assert all(seconds >= 0 for seconds in result["per_page_seconds"])
    assert result["total_seconds"] >= sum(result["per_page_seconds"]) * 0.5
