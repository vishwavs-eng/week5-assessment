"""Generate the sample files used by every demo and test.

No source files were provided with the assignment, so these are clearly
labelled STAND-IN samples with known content:
  policy.pdf          12-page digital policy PDF (First Half Task 1)
  scanned.pdf         image-only scanned PDF, no text layer (First Half Task 2)
  scanned_original.txt  the known original text of scanned page 1
  handbook.docx       8 headings, 2 tables (Second Half Task 1)
  employees.xlsx      Employees (120, 5), Leaves (350, 4) (Second Half Task 1)
  sample.html         page with nav/script/footer boilerplate (Second Half Task 2)
  slides.pptx         bonus presentation (Second Half Task 2 bonus)

Run:  python examples/generate_samples.py
"""
from __future__ import annotations

import io
import random
from pathlib import Path

import fitz  # PyMuPDF
from docx import Document
from openpyxl import Workbook
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.util import Inches, Pt

EXAMPLES_DIR = Path(__file__).resolve().parent

# ---------------------------------------------------------------- policy.pdf
# (heading, [paragraphs]) per page; page 3 = Leave Policy, page 5 = Attendance
# to match the shape of the expected output in the task sheet.
POLICY_PAGES: list[tuple[str, list[str]]] = [
    ("Company Policy Handbook", [
        "Welcome to the company policy handbook. This document explains the "
        "rules every employee is expected to follow.",
        "Please read all sections carefully and contact Human Resources if "
        "anything is unclear.",
    ]),
    ("Introduction", [
        "This handbook applies to all full-time and part-time employees of "
        "the company, across every office location.",
        "Policies may be updated from time to time. The latest version is "
        "always available on the company intranet.",
    ]),
    ("Leave Policy", [
        "Employees receive 12 days of casual leave and 10 days of sick leave "
        "every year.",
        "Leave must be applied for at least two days in advance through the "
        "HR portal, except in medical emergencies.",
        "Unused casual leave does not carry forward to the next year.",
    ]),
    ("Holidays", [
        "The company observes 10 public holidays every year, published in "
        "the annual holiday calendar.",
        "Employees may choose two optional holidays from the approved list.",
    ]),
    ("Attendance", [
        "Employees must mark attendance by 9:30 AM every working day using "
        "the biometric system or the mobile app.",
        "Three late arrivals in a month will be treated as one day of leave.",
    ]),
    ("Working Hours", [
        "Standard working hours are 9:00 AM to 6:00 PM, Monday to Friday, "
        "with a one-hour lunch break.",
        "Overtime must be approved in advance by the reporting manager.",
    ]),
    ("Remote Work", [
        "Employees may work from home up to two days per week with manager "
        "approval.",
        "A stable internet connection and availability on chat during "
        "working hours are mandatory for remote days.",
    ]),
    ("Code of Conduct", [
        "Employees must treat colleagues, customers and partners with "
        "respect at all times.",
        "Harassment, discrimination and dishonesty are grounds for "
        "disciplinary action, up to termination.",
    ]),
    ("Benefits", [
        "The company provides health insurance for employees and their "
        "immediate family members.",
        "Employees receive a learning allowance every year for courses and "
        "certifications.",
    ]),
    ("Travel Policy", [
        "Business travel must be booked through the approved travel desk at "
        "least five days in advance.",
        "Travel expenses are reimbursed within fifteen days of submitting "
        "the claim with bills.",
    ]),
    ("Information Security", [
        "Never share your password or one-time codes with anyone, including "
        "IT support.",
        "Company data must not be copied to personal devices or personal "
        "email accounts.",
    ]),
    ("Appendix", [
        "For questions about any policy in this handbook, contact the HR "
        "team at hr@example.com.",
        "Acknowledgement: by continuing employment, you agree to follow "
        "the policies in this handbook.",
    ]),
]


def make_policy_pdf(path: Path) -> None:
    doc = fitz.open()
    for heading, paragraphs in POLICY_PAGES:
        page = doc.new_page(width=595, height=842)  # A4
        page.insert_textbox(
            fitz.Rect(60, 60, 535, 110), heading,
            fontsize=20, fontname="hebo",  # Helvetica-Bold
        )
        y = 140
        for paragraph in paragraphs:
            page.insert_textbox(
                fitz.Rect(60, y, 535, y + 90), paragraph,
                fontsize=11, fontname="helv",
            )
            y += 110
        page.insert_textbox(
            fitz.Rect(60, 780, 535, 810),
            "Sample stand-in document generated for Week 5 Day 1.",
            fontsize=9, fontname="heit",
        )
    doc.save(path)
    doc.close()


# ---------------------------------------------------------------- scanned.pdf
SCANNED_ORIGINAL = (
    "Office Notice\n"
    "The office will remain closed on Friday for maintenance work.\n"
    "All employees should work from home on that day.\n"
    "The IT team will upgrade the network switches during the closure.\n"
    "Please save your work and shut down your computers on Thursday evening.\n"
    "Normal office hours will resume on Monday morning at nine.\n"
    "Contact the facilities team if you have any questions."
)

# Bonus page: Tamil/English mixed text for lang="eng+tam".
MIXED_ORIGINAL = (
    "Welcome to the Chennai office\n"
    "வணக்கம் நண்பர்களே\n"
    "The meeting starts at ten in the morning\n"
    "நன்றி"
)


def _font(size: int, tamil: bool = False) -> ImageFont.FreeTypeFont:
    candidates = (
        ["/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf",
         "/usr/share/fonts/truetype/noto/NotoSerifTamil-Regular.ttf"]
        if tamil else
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
         "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"]
    )
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def _text_image(lines: list[tuple[str, bool]], width: int = 1700, height: int = 2200) -> Image.Image:
    """Render (text, is_tamil) lines onto a white page image (a 'scan')."""
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    y = 160
    for text, is_tamil in lines:
        font = _font(56 if y == 160 else 46, tamil=is_tamil)
        draw.text((140, y), text, fill="black", font=font)
        y += 110
    return image


def make_scanned_pdf(path: Path) -> None:
    """Image-only PDF: pages are pictures, so there is no text layer."""
    english_lines = [(line, False) for line in SCANNED_ORIGINAL.splitlines()]
    mixed_lines = [
        ("Welcome to the Chennai office", False),
        ("வணக்கம் நண்பர்களே", True),
        ("The meeting starts at ten in the morning", False),
        ("நன்றி", True),
    ]
    doc = fitz.open()
    for lines in (english_lines, mixed_lines):
        image = _text_image(lines)
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=88)
        page = doc.new_page(width=595, height=842)
        page.insert_image(page.rect, stream=buffer.getvalue())
    doc.save(path)
    doc.close()


# ---------------------------------------------------------------- handbook.docx
def make_handbook_docx(path: Path) -> None:
    document = Document()
    sections = [
        ("Employee Handbook", 1, "Welcome to the employee handbook. "
         "This sample stand-in document explains company policies."),
        ("Leave Policy", 1, "Employees receive 12 days of casual leave "
         "and 10 days of sick leave every year."),
        ("Casual Leave", 2, "Casual leave must be applied for at least "
         "two days in advance through the HR portal."),
        ("Sick Leave", 2, "Sick leave can be informed on the same day. "
         "A medical certificate is needed beyond three days."),
        ("Attendance", 1, "Mark attendance by 9:30 AM every working day."),
        ("Working Hours", 1, "Standard hours are 9:00 AM to 6:00 PM, "
         "Monday to Friday."),
        ("Remote Work", 1, "Work from home is allowed up to two days "
         "per week with manager approval."),
        ("Code of Conduct", 1, "Treat colleagues and customers with "
         "respect at all times."),
    ]
    for heading, level, paragraph in sections:
        document.add_heading(heading, level=level)
        document.add_paragraph(paragraph)

    # Table 1: departments
    table = document.add_table(rows=1, cols=3)
    for i, header in enumerate(["Department", "Head", "Location"]):
        table.rows[0].cells[i].text = header
    for row in [("Sales", "Priya", "Chennai"), ("Engineering", "Rahul", "Bengaluru"),
                ("Human Resources", "Meera", "Hyderabad")]:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = value

    # Table 2: leave types, with a merged header cell (merged-cell handling)
    table = document.add_table(rows=1, cols=3)
    header = table.rows[0].cells
    header[0].merge(header[1])
    header[0].text = "Leave Type"
    header[2].text = "Days per Year"
    for row in [("Casual Leave", "", "12"), ("Sick Leave", "", "10"),
                ("Earned Leave", "", "15")]:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = value

    document.save(str(path))


# ---------------------------------------------------------------- employees.xlsx
def make_employees_xlsx(path: Path) -> None:
    rng = random.Random(42)
    workbook = Workbook()

    first_names = ["Arun", "Priya", "Rahul", "Meera", "Karthik", "Ananya",
                   "Vijay", "Divya", "Manoj", "Kavitha", "Suresh", "Lakshmi"]
    departments = ["Sales", "Engineering", "Human Resources", "Finance", "Support"]
    cities = ["Chennai", "Bengaluru", "Hyderabad", "Coimbatore", "Madurai"]

    employees = workbook.active
    employees.title = "Employees"
    employees.append(["Name", "Department", "Salary", "City", "Email"])
    employees.append(["Arun", "Sales", 30000, "Chennai", "arun@example.com"])
    for i in range(119):
        name = rng.choice(first_names)
        city = rng.choice(cities)
        if i % 17 == 0:
            city = None  # empty cells must be handled safely
        employees.append([
            name,
            rng.choice(departments),
            rng.randrange(25000, 90001, 5000),
            city,
            f"{name.lower()}{i}@example.com",
        ])
    # Merged cells in the data area: secondary cell reads back as empty/NaN.
    employees.merge_cells("D6:E6")

    leaves = workbook.create_sheet("Leaves")
    leaves.append(["Name", "LeaveType", "Days", "Status"])
    leave_types = ["Casual", "Sick", "Earned"]
    statuses = ["Approved", "Pending", "Rejected"]
    for i in range(350):
        leaves.append([
            rng.choice(first_names),
            rng.choice(leave_types),
            rng.randint(1, 10),
            rng.choice(statuses) if i % 23 else None,  # some empty cells
        ])

    workbook.save(str(path))


# ---------------------------------------------------------------- sample.html
SAMPLE_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <title>Company Leave Policy</title>
  <style>body { font-family: sans-serif; }</style>
  <script>console.log("tracking script that must be removed");</script>
</head>
<body>
  <header><p>Company Intranet Header - must be removed</p></header>
  <nav>
    <a href="/">Home</a> <a href="/policies">Policies</a>
    <a href="/hr">Human Resources</a>
  </nav>
  <aside><p>Sidebar advertisement - must be removed</p></aside>
  <main>
    <h1>Leave Policy</h1>
    <p>Employees receive 12 days of casual leave every year.</p>
    <p>Sick leave is 10 days per year and can be informed on the same day.</p>
    <h2>How to Apply</h2>
    <p>Apply for leave at least two days in advance through the HR portal.</p>
  </main>
  <footer><p>Copyright 2026 Example Company - footer must be removed</p></footer>
  <script src="analytics.js"></script>
</body>
</html>
"""


# ---------------------------------------------------------------- slides.pptx (bonus)
def make_slides_pptx(path: Path) -> None:
    presentation = Presentation()
    slides = [
        ("Quarterly Review", ["Revenue grew 12 percent", "New customers: 340"]),
        ("Product Updates", ["Mobile app version 2.0 released",
                             "Offline mode is now available"]),
        ("Next Quarter Goals", ["Launch in two new cities",
                                "Hire five support engineers"]),
    ]
    for title, bullets in slides:
        slide = presentation.slides.add_slide(presentation.slide_layouts[6])  # blank
        title_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(8), Inches(0.8))
        run = title_box.text_frame.paragraphs[0].add_run()
        run.text = title
        run.font.size = Pt(32)
        run.font.bold = True
        body_box = slide.shapes.add_textbox(Inches(0.6), Inches(1.6), Inches(8), Inches(3))
        frame = body_box.text_frame
        for i, bullet in enumerate(bullets):
            paragraph = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
            run = paragraph.add_run()
            run.text = bullet
            run.font.size = Pt(20)
    presentation.save(str(path))


def main() -> None:
    make_policy_pdf(EXAMPLES_DIR / "policy.pdf")
    make_scanned_pdf(EXAMPLES_DIR / "scanned.pdf")
    (EXAMPLES_DIR / "scanned_original.txt").write_text(
        SCANNED_ORIGINAL + "\n", encoding="utf-8"
    )
    make_handbook_docx(EXAMPLES_DIR / "handbook.docx")
    make_employees_xlsx(EXAMPLES_DIR / "employees.xlsx")
    (EXAMPLES_DIR / "sample.html").write_text(SAMPLE_HTML, encoding="utf-8")
    make_slides_pptx(EXAMPLES_DIR / "slides.pptx")
    print("Sample stand-in files generated in", EXAMPLES_DIR)


if __name__ == "__main__":
    main()
