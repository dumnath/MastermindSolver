from datetime import datetime
import json
from pathlib import Path
from ..config import history_path

REQUIRED = {
    "game": {"date", "secret", "guesses", "won", "used_hints", "settings"},
    "simulation": {"date", "display", "results", "nb", "solver", "settings"},
    "comparison": {"date", "display", "results", "nb", "settings"},
}

def save_entry(kind, data) :
    now = datetime.now()
    entry = {"kind": kind, "date": now.isoformat(), **data}
    path = history_path / f"{now:%Y%m%d_%H%M%S_%f}_{kind}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(entry, f, indent=2)

def load_history() :
    entries = []
    for path in sorted(history_path.glob('*.json'), reverse=True) :
        try :
            with open(path, encoding="utf-8") as file:
                entry = json.load(file)
            kind = entry.get("kind") if isinstance(entry, dict) else None
            if kind not in REQUIRED or not REQUIRED[kind] <= entry.keys():
                continue
            entry["path"] = str(path)
            entries.append(entry)
        except (OSError, ValueError) :
            print(f"Impossible to read file (OSError or ValueError): {path}")
    return entries

def delete_entry(entry) :
    Path(entry["path"]).unlink(missing_ok=True)