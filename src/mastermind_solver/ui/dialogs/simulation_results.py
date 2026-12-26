from PySide6.QtWidgets import QWidget, QVBoxLayout, QScrollArea
from mastermind_solver.core import export
from mastermind_solver.ui.dialogs.results_base import ResultsWindow

class SimulationResultsWindow(ResultsWindow) :
    def __init__(self, parent, display, results, nb_simulations, solver_name, settings):
        super().__init__(parent, display, results, nb_simulations, settings)

        self.setWindowTitle("Simulation Results")

        self.solver_name = solver_name

        self.stats_layout = QVBoxLayout()

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)

        self.scroll_widget = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_widget)

        self.scroll_area.setWidget(self.scroll_widget)
        self.stats_layout.addWidget(self.scroll_area)

        self.results_layout = self.display_results(self.solver_name, self.results)
        self.scroll_layout.addLayout(self.results_layout)

        self.btn_layout = self.create_button_layout()
        
        if self.display["graph"] :
            if self.results_layout.count() > 1:
                self.setMinimumSize(800, 500)
                self.main_layout.addLayout(self.stats_layout, 1)
                self.main_layout.addLayout(self.graph_layout, 2)
                self.stats_layout.addLayout(self.btn_layout)
            else :
                self.main_layout.addLayout(self.graph_layout, 1)
                self.graph_layout.addLayout(self.btn_layout)
        else:
            self.setFixedWidth(350)
            self.main_layout.addLayout(self.stats_layout, 1)
            self.stats_layout.addLayout(self.btn_layout)

    def export_json(self) :
        path = self.ask_save_path("JSON Files (*.json)")
        if path :
            data = export.simulation_json(self.settings, self.nb_simulations, self.solver_name, self.results)
            self.write_file(export.write_json, path, data)
        
    def export_csv(self) :
        path = self.ask_save_path("CSV Files (*.csv)")
        if path :
            rows = export.simulation_rows(self.settings, self.nb_simulations, self.solver_name, self.results)
            self.write_file(export.write_csv, path, rows)