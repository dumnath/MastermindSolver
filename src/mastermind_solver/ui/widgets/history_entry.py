from PySide6.QtWidgets import QHBoxLayout, QLabel, QGroupBox, QMenu, QToolButton
from PySide6.QtCore import Signal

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