from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QScrollArea, QMessageBox
from PySide6.QtCore import Qt
from mastermind_solver.core import history_store
from mastermind_solver.ui.dialogs import SimulationResultsWindow, ComparisonResultsWindow, GameResultsWindow
from mastermind_solver.ui.widgets.history_entry import HistoryEntry

class HistoryFrame(QWidget) :
    def __init__(self, parent) :
        super().__init__(parent)
        self.parent = parent

        self.main_layout = QVBoxLayout(self)

        self.title = QLabel("History")
        self.title.setProperty("title", True)
        self.title.setAlignment(Qt.AlignCenter)
        self.main_layout.addWidget(self.title)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area_widget = QWidget()
        self.scroll_area.setWidget(self.scroll_area_widget)

        self.scroll_area_layout = QVBoxLayout(self.scroll_area_widget)
        self.main_layout.addWidget(self.scroll_area)
        self.entries = history_store.load_history()
        if len(self.entries) == 0:
            label = QLabel("The history is empty. \nLaunch a simulation or play a game to create history entries.")
            label.setProperty("sub-title", True)
            label.setAlignment(Qt.AlignCenter)
            self.scroll_area_layout.addWidget(label)
        else:
            for e in self.entries:
                entry_gb = HistoryEntry(self, e)
                entry_gb.open_requested.connect(self.open_entry)
                entry_gb.delete_requested.connect(self.delete_entry)
                self.scroll_area_layout.addWidget(entry_gb)

    def open_entry(self, entry):
        if entry['kind'] == "simulation" :
            self.results_display = SimulationResultsWindow(self.parent, entry["display"], entry["results"], entry["nb"], entry["solver"], entry["settings"])
            self.results_display.exec()
        elif entry['kind'] == "comparison":
            self.comparison_display = ComparisonResultsWindow(self.parent, entry["display"], entry["results"], entry["nb"], entry["settings"])
            self.comparison_display.exec()
        elif entry['kind'] == "game":
            self.game_display = GameResultsWindow(self.parent, entry["secret"], entry["guesses"], entry["won"], entry["used_hints"], entry["settings"])
            self.game_display.exec()
        else :
            QMessageBox.critical(self, "Error", "Unkown type of history entry")

    def delete_entry(self, entry):   
        reply = QMessageBox.question(
            self,
            "Delete entry",
        "Are you sure you want to delete this entry",
        QMessageBox.Yes | QMessageBox.No
        )

        if reply != QMessageBox.Yes:
            return

        try :
            history_store.delete_entry(entry)
        except OSError as error:
            QMessageBox.warning(self, "Error", f"Unable to delete the entry:\n{error}")
            return

        self.parent.show_history()