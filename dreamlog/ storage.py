import json, os, time, uuid
from pathlib import Path

DATA_PATH = Path("data/dreams.jsonl")

def add_entry(text: str) -> str:
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "id": str(uuid.uuid4())[:8],
        "ts": int(time.time()),
        "text": text.strip()
    }
    with DATA_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry["id"]

def load_entries():
    if not DATA_PATH.exists():
        return []
    entries = []
    with DATA_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                entries.append(json.loads(line))
    return entries
