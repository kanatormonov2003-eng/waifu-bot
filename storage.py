import json, os, threading
DB_FILE = os.path.join(os.path.dirname(__file__), "storage.json")
_lock = threading.Lock()

def _ensure():
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump({"players":{}}, f, ensure_ascii=False, indent=2)

def load_db():
    _ensure()
    with _lock, open(DB_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_db(data):
    tmp = DB_FILE + ".tmp"
    with _lock, open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, DB_FILE)
