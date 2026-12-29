import os
from datetime import datetime, timezone
from hashing import file_hash, load_registry, save_registry, needs_reindex

def get_chunks(path):
    chunks = []
    text = ""
    if path.endswith(".pdf"):
        from PyPDF2 import PdfReader
        reader = PdfReader(path)
        for i, page in enumerate(reader.pages):
            t = page.extract_text() or ""
            chunks.append({"text": t[:500], "metadata": {"source": path, "page": i+1, "section": "General", "created_at": str(datetime.now().date())}})
        return chunks
    elif path.endswith(".docx"):
        from docx import Document
        doc = Document(path)
        text = "\n".join([p.text for p in doc.paragraphs])
    elif path.endswith(".xlsx"):
        import openpyxl
        wb = openpyxl.load_workbook(path)
        text = str([[c.value for c in row] for row in wb.active.iter_rows()])
    else:
        with open(path) as f:
            text = f.read()

    for i in range(0, len(text), 500):
        chunks.append({"text": text[i:i+500], "metadata": {"source": path, "page": 1, "section": "General", "created_at": str(datetime.now().date())}})
    return chunks

def ingest(path):
    name = os.path.basename(path)
    if not needs_reindex(path):
        print(f"{name} unchanged -> skipped")
        return
    chunks = get_chunks(path)
    reg = load_registry()
    is_new = name not in reg
    reg[name] = {
        "hash": file_hash(path),
        "file_name": name,
        "pages": len(chunks),
        "created_at": str(datetime.now().date()),
        "last_synced_at": datetime.now(timezone.utc).isoformat()
    }
    save_registry(reg)
    status = "new -> indexed" if is_new else "changed -> re-indexed"
    print(f"{name} {status} ({len(chunks)} chunks)")

if __name__ == "__main__":
    for f in ["policy.pdf", "leave.docx", "new.xlsx"]:
        if os.path.exists(f):
            ingest(f)