from fastapi import FastAPI
from tasks import ingest_document

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Week5 Day2 API running"}

@app.post("/ingest")
def ingest(path: str = "leave.docx"):
    task = ingest_document.delay(path)
    return {"task_id": task.id}

@app.get("/ingest/{task_id}")
def check(task_id: str):
    task = ingest_document.AsyncResult(task_id)
    return {"status": task.status}