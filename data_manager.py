import json
import os

DATA_FILE = "data.json"

def load_data():
    """JSON dosyasını yükler."""
    if not os.path.exists(DATA_FILE):
        return {"categories": [], "machines": []}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {"categories": [], "machines": []}


def save_data(data):
    """Veriyi JSON dosyasına kaydeder."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
