"""Second Half Task 2 (part) - HTML Parsing with BeautifulSoup.

Navigation, scripts, footers (plus header/aside/style boilerplate) are
removed before extracting text with get_text(separator="\\n", strip=True).
"""
from __future__ import annotations

from pathlib import Path

from bs4 import BeautifulSoup

BOILERPLATE_TAGS = ["nav", "script", "footer", "header", "aside", "style", "noscript"]


def parse_html(html: str) -> str:
    """Extract clean text from an HTML string, boilerplate removed."""
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(BOILERPLATE_TAGS):
        tag.decompose()
    return soup.get_text(separator="\n", strip=True)


def parse_html_file(html_path: str | Path) -> str:
    """Extract clean text from a local HTML file (offline demo path)."""
    return parse_html(Path(html_path).read_text(encoding="utf-8"))


def parse_html_url(url: str, timeout: float = 10.0) -> str:
    """Fetch a web page with requests and extract clean text."""
    import requests

    response = requests.get(
        url, timeout=timeout, headers={"User-Agent": "enterprise-document-processing/1.0"}
    )
    response.raise_for_status()
    return parse_html(response.text)
