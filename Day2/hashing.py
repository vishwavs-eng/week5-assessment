import hashlib, json, os
from datetime import datetime, timezone

REGISTRY_FILE = "index_registry.json"

def file_hash(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()

def load_registry():
    if os.path.exists(REGISTRY_FILE):
        with open(REGISTRY_FILE) as f:
            return json.load(f)
    return {}

def save_registry(reg):
    with open(REGISTRY_FILE, "w") as f:
        json.dump(reg, f, indent=2)

def needs_reindex(path):
    reg = load_registry()
    name = os.path.basename(path)
    if name not in reg:
        return True
    return reg[name]["hash"] != file_hash(path)