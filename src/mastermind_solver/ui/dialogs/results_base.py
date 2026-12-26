from PySide6.QtWidgets import (QHBoxLayout, QVBoxLayout, QLabel, QDialog, 
                               QFileDialog, QMessageBox, QPushButton)
from PySide6.QtGui import Qt
import pyqtgraph as pg
from mastermind_solver.core.stats import median, quartiles, interquartile_range, variance, standard_deviation
from mastermind_solver.solvers import SOLVERS
from mastermind_solver.ui.dialogs.formatting import format_number

class ResultsWindow(QDialog) :
    def __init__(self, parent, display, results, nb_simulations, settings) :
        super().__init__(parent)

        self.parent = parent
        self.display = display
        self.results = results
        self.nb_simulations = nb_simulations
        self.settings = settings
        self.decimal = self.parent.simulation_settings["decimal"]
        
        self.main_layout = QHBoxLayout()
        self.setLayout(self.main_layout)

        self.graph_layout = QVBoxLayout()

        self.graph_title = QLabel("Guess Distribution")
        self.graph_title.setAlignment(Qt.AlignCenter)
        self.graph_layout.addWidget(self.graph_title)

        self.graph = pg.PlotWidget()
        self.graph.setBackground(self.parent.plot_color())
        self.graph.setLabel("left", "Number of games")
        self.graph.setLabel("bottom", "Number of guesses")
        self.graphlegend = self.graph.addLegend()
        self.graph_layout.addWidget(self.graph)

    def display_results(self, solver_name, results) :
        layout = QVBoxLayout()
        solver_title = QLabel(solver_name)
        solver_title.setAlignment(Qt.AlignCenter)
        layout.addWidget(solver_title)
        delta_time, average_delta_time, average_tries, min_tries, max_tries, tries_list = results
        if self.display["total_time"] :
            total_time_label = QLabel(f"Total time : \n{format_number(delta_time, self.decimal)}")
            total_time_label.setProperty("result", True)
            layout.addWidget(total_time_label)
        if self.display["average_time"] :
            average_time_label = QLabel(f"Average time : \n{format_number(average_delta_time, self.decimal)}")
            average_time_label.setProperty("result", True)
            layout.addWidget(average_time_label)
        if self.display["average_guesses"] :
            average_guesses_label = QLabel(f"Average number of guesses : \n{format_number(average_tries, self.decimal)}")
            average_guesses_label.setProperty("result", True)
            layout.addWidget(average_guesses_label)
        if self.display["min_guesses"] :
            min_guesses_label = QLabel(f"Minimum number of guesses : \n{min_tries}")
            min_guesses_label.setProperty("result", True)
            layout.addWidget(min_guesses_label)
        if self.display["max_guesses"] :
            max_guesses_label = QLabel(f"Maximum number of guesses : \n{max_tries}")
            max_guesses_label.setProperty("result", True)
            layout.addWidget(max_guesses_label)
        if self.display["median"]:
            median_label = QLabel(f"Median : \n{median(tries_list)}")
            median_label.setProperty("result", True)
            layout.addWidget(median_label)
        if self.display["quartiles"]:
            quartiles_label = QLabel(f"First Quartile : \n{quartiles(tries_list)[0]} \nThird Quartile : \n{quartiles(tries_list)[1]}")
            quartiles_label.setProperty("result", True)
            layout.addWidget(quartiles_label)
        if self.display["iqr"]:
            iqr_label = QLabel(f"Interquartile Range : \n{interquartile_range(tries_list)}")
            iqr_label.setProperty("result", True)
            layout.addWidget(iqr_label)
        if self.display["std_dev"]:
            std_dev_label = QLabel(f"Standard Deviation : \n{format_number(standard_deviation(tries_list), self.decimal)}")
            std_dev_label.setProperty("result", True)
            layout.addWidget(std_dev_label)
        if self.display["variance"]:
            variance_label = QLabel(f"Variance : \n{format_number(variance(tries_list), self.decimal)}")
            variance_label.setProperty("result", True)
            layout.addWidget(variance_label)
        if self.display["graph"] :
            self.display_graph(solver_name, tries_list)
        return layout

    def display_graph(self, solver_name, tries_list) :
        distribution = {}

        for tries in tries_list :
            distribution[tries] = distribution.get(tries, 0) + 1
        x = sorted(distribution.keys())
        y = [distribution[value] for value in x]

        
        bars = pg.BarGraphItem(
            x=x,
            height=y,
            width=0.6,
            brush=pg.mkBrush(color=SOLVERS[solver_name].color),
            pen=pg.mkPen(color=SOLVERS[solver_name].color)
        )
        self.graph.addItem(bars)
        self.graphlegend.addItem(bars, solver_name)

    def format(self, number, decimal):
        if number == int(number):
            return str(int(number))
        return f"{number:.{decimal}f}"
    
    def save(self) :
        save_format = self.parent.simulation_settings["save_format"]
        if save_format == ".json" :
            self.export_json()
        elif save_format == ".csv" :
            self.export_csv()

    def write_file(self, writer, path, data):
        try:
            writer(path, data)
        except OSError as error:
            QMessageBox.warning(self, "Error", f"Unable to save the file:\n{error}")
        else:
            QMessageBox.information(self, "Information", "The results have correctly been saved")

    def ask_save_path(self, file_filter):
        path, _ = QFileDialog.getSaveFileName(self, "Save Results", filter=file_filter)
        return path
    def create_button_layout(self):
        layout = QHBoxLayout()
        self.close_btn = QPushButton("Close")
        self.close_btn.clicked.connect(self.close)
        layout.addWidget(self.close_btn)
        self.save_btn = QPushButton("Save Results")
        self.save_btn.clicked.connect(self.save)
        layout.addWidget(self.save_btn)
        return layout

    def export_json(self):
        raise NotImplementedError

    def export_csv(self):
        raise NotImplementedError