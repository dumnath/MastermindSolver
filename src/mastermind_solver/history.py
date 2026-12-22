from datetime import datetime
import json
from pathlib import Path
from mastermind_solver.config import history_path
from PySide6.QtWidgets import QHBoxLayout, QLabel, QGroupBox, QMenu, QMessageBox, QToolButton
from PySide6.QtCore import Signal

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

class HistoryEntry(QGroupBox):
    open_requested = Signal(dict)
    delete_requested = Signal(dict)
    def __init__(self, parent, entry):
        super().__init__(parent)

        self.entry = entry

        self.layout = QHBoxLayout()
        self.setLayout(self.layout)

        names = {
            "game" : "Game",
            "simulation" : "Simulation",
            "comparison" : "Comparison"
        }
        self.date = entry["date"][:16].replace("T", " ")
        self.label = QLabel(f"{self.date}  -  {names[entry['kind']]}")

        self.menu_tbtn = QToolButton()
        self.menu_tbtn.setProperty("history", True)
        self.menu_tbtn.setPopupMode(
            QToolButton.InstantPopup
        )
        self.menu_tbtn.setText("...")

        self.menu = QMenu()
        
        open_action = self.menu.addAction("Open")
        delete_action = self.menu.addAction("Delete")

        open_action.triggered.connect(lambda : self.open_requested.emit(self.entry))
        delete_action.triggered.connect(lambda : self.delete_requested.emit(self.entry))

        self.menu_tbtn.setMenu(self.menu)

        self.layout.addWidget(self.label)
        self.layout.addStretch()
        self.layout.addWidget(self.menu_tbtn)