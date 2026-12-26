from PySide6.QtWidgets import QWidget, QVBoxLayout, QScrollArea, QHBoxLayout
from mastermind_solver.core import export
from mastermind_solver.ui.dialogs.results_base import ResultsWindow

class ComparisonResultsWindow(ResultsWindow) :
    def __init__(self, parent, display, results, nb_simulations, settings):
        super().__init__(parent, display, results, nb_simulations, settings)

        self.setWindowTitle("Comparison Results")

        self.stats_layout = QVBoxLayout()

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)

        self.scroll_widget = QWidget()
        self.scroll_layout = QHBoxLayout(self.scroll_widget)

        self.scroll_area.setWidget(self.scroll_widget)
        self.stats_layout.addWidget(self.scroll_area)

        for solver_name, result in self.results.items() :
            layout = self.display_results(solver_name, result)

            if layout.count() > 1:
                self.scroll_layout.addLayout(layout)

        
        self.btn_layout = self.create_button_layout()
        
        if self.display["graph"]:
            if self.scroll_layout.count() > 0:
                self.setMinimumSize(1000, 500)
                self.main_layout.addLayout(self.stats_layout, 1)
                self.main_layout.addLayout(self.graph_layout, 1)
                self.stats_layout.addLayout(self.btn_layout)
            else :
                self.main_layout.addLayout(self.graph_layout, 1)
                self.graph_layout.addLayout(self.btn_layout)
        else:
            self.setMinimumWidth(300)
            self.main_layout.addLayout(self.stats_layout, 1)
            self.stats_layout.addLayout(self.btn_layout)

    def export_json(self) :
        path = self.ask_save_path("JSON Files (*.json)")
        if path :
            data = export.comparison_json(self.settings, self.nb_simulations, self.results)
            self.write_file(export.write_json, path, data)

    def export_csv(self) :
        path = self.ask_save_path("CSV Files (*.csv)")
        if path :
            data = export.comparison_rows(self.settings, self.nb_simulations, self.results)
            self.write_file(export.write_csv, path, data)