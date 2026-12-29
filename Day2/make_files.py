from docx import Document
import openpyxl
from PyPDF2 import PdfWriter

# leave.docx
doc = Document()
doc.add_heading("Leave Policy", 0)
for i in range(30):
    doc.add_paragraph(f"This is leave policy line {i}. Employee can take leave as per company rules. "*5)
doc.save("leave.docx")

# new.xlsx
wb = openpyxl.Workbook()
ws = wb.active
for r in range(1, 31):
    ws.append([f"Employee{r}", "Salary", r*1000])
wb.save("new.xlsx")

# policy.pdf - dummy empty pdf
writer = PdfWriter()
writer.add_blank_page(200, 200)
with open("policy.pdf", "wb") as f:
    writer.write(f)

print("3 files created!")