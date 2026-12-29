import time
from celery import Celery

# Docker illa naala SQLite broker - Redis ku same concept dhaan
app = Celery("tasks", broker="sqla+sqlite:///celery_broker.db", backend="db+sqlite:///celery_backend.db")

@app.task(bind=True, autoretry_for=(Exception,), retry_backoff=True, retry_backoff_max=10, max_retries=3)
def ingest_document(self, path):
    print(f"Worker start: {path}")
    time.sleep(5)  # periya file process pandra maari 5 sec delay
    from ingestion import ingest
    ingest(path)
    print(f"Worker done: {path}")
    return f"Done {path}"