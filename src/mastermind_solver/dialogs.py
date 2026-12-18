from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QScrollArea, 
                               QDialog, QFileDialog, QMessageBox, QGridLayout)
from PySide6.QtGui import Qt
import pyqtgraph as pg
import datetime
import json
import csv
from mastermind_solver.statistics import median, quartiles, interquartile_range, variance, standard_deviation

SOLVER_COLORS = {"Random Solver" : "blue",
                 "Excluding Random Solver" : "yellow",
                 "Six Colors Solver" : "red",
                 "Excluding Six Colors Solver" : "green",
                 "Excluding Solver" : "cyan",
                 "Knuth Algorithm Solver" : "orange",
                 "Entropy Solver" : "purple"
}



class ResultsWindow(QDialog) :
    def __init__(self, parent, display, results, nb_simulations, settings) :
        super().__init__(parent)

        self.parent = parent
        self.display = display
        self.results = results
        self.nb_simulations = nb_simulations
        self.settings = settings
        self.decimal = self.settings["decimal"]
        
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
            total_time_label = QLabel(f"Total time : \n{self.format(delta_time, self.decimal)}")
            total_time_label.setProperty("result", True)
            layout.addWidget(total_time_label)
        if self.display["average_time"] :
            average_time_label = QLabel(f"Average time : \n{self.format(average_delta_time, self.decimal)}")
            average_time_label.setProperty("result", True)
            layout.addWidget(average_time_label)
        if self.display["average_guesses"] :
            average_guesses_label = QLabel(f"Average number of guesses : \n{self.format(average_tries, self.decimal)}")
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
            std_dev_label = QLabel(f"Standard Deviation : \n{self.format(standard_deviation(tries_list), self.decimal)}")
            std_dev_label.setProperty("result", True)
            layout.addWidget(std_dev_label)
        if self.display["variance"]:
            variance_label = QLabel(f"Variance : \n{self.format(variance(tries_list), self.decimal)}")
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
            brush=pg.mkBrush(color=SOLVER_COLORS[solver_name]),
            pen=pg.mkPen(color=SOLVER_COLORS[solver_name])
        )
        self.graph.addItem(bars)
        self.graphlegend.addItem(bars, solver_name)

    def format(self, number, decimal):
        if number == int(number):
            return str(int(number))
        return f"{number:.{decimal}f}"

    def get_general_infos(self) :
        return {"Date" : datetime.date.today().strftime("%d-%m-%Y"),
                "Number of games" : self.nb_simulations,
                "Code length" : self.settings["length"],
                "Number of colors" : self.settings["nb_colors"],
                "Repetitions" : self.settings["repetitions"],
                "Seed used" : self.settings["seed"] if self.settings["seed_bool"] else "None" }

    def get_solver_data(self, solver_name, result) :
        delta_time, average_delta_time, average_tries, min_tries, max_tries, tries_list = result
        return {"Name" : solver_name,
                "Total time" : delta_time,
                "Average time" : average_delta_time,
                "Average guesses" : average_tries,
                "Min guesses" : min_tries, 
                "Max guesses" : max_tries,
                "Median" : median(tries_list),
                "Quartiles" : quartiles(tries_list),
                "Interquartile range" : interquartile_range(tries_list),
                "Standard deviation" : standard_deviation(tries_list),
                "Variance" : variance(tries_list)}

    def save_file_json(self, data) :
        file_path, _ = QFileDialog.getSaveFileName(self, "Save Results", filter="JSON Files (*.json)")
        if file_path :
            with open(file_path, "w", encoding="utf-8") as file:
                json.dump(data, file, indent=4, ensure_ascii=False)

            QMessageBox.information(self, "Information", "The results have correctly been saved")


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

        self.btn_layout = QHBoxLayout()
        self.close_btn = QPushButton("Close")
        self.close_btn.clicked.connect(self.close)
        self.btn_layout.addWidget(self.close_btn)
        self.save_btn = QPushButton("Save Results")
        self.save_btn.clicked.connect(self.save)
        self.btn_layout.addWidget(self.save_btn)
        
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

    def save(self) :
        if self.settings["save_format"] == ".json" :
            self.export_json()
        elif self.settings["save_format"] == ".csv" :
            self.export_csv()

    def export_json(self) :
        general_infos = self.get_general_infos()
        solver = self.get_solver_data(self.solver_name, self.results)
        
        data = {"Simulation" : 
                    {"General Infos" : general_infos,
                     "Solvers" : solver
                 }
                }
        self.save_file_json(data)

    def export_csv(self) :
        data = {
            **self.get_general_infos(),
            **self.get_solver_data(self.solver_name, self.results)
        }

        file_path, _ = QFileDialog.getSaveFileName(self, "Save Results", filter="CSV Files (*.csv)")
        if file_path :
            with open(file_path, "w", newline = "", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=data.keys())
                writer.writeheader()
                writer.writerow(data)

            QMessageBox.information(self, "Information", "The results have correctly been saved")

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

        
        self.btn_layout = QHBoxLayout()
        self.close_btn = QPushButton("Close")
        self.close_btn.clicked.connect(self.close)
        self.btn_layout.addWidget(self.close_btn)
        self.save_btn = QPushButton("Save Results")
        self.save_btn.clicked.connect(self.save)
        self.btn_layout.addWidget(self.save_btn)
        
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

    def save(self) :
        if self.settings["save_format"] == ".json" :
            self.export_json()
        elif self.settings["save_format"] == ".csv" :
            self.export_csv()

    def export_json(self) :
        general_infos = self.get_general_infos()
        solvers = []
        for solver_name, result in self.results.items() :   
            solver = self.get_solver_data(solver_name, result)
            solvers.append(solver)
        data = {"Simulation" : 
                    {"General Infos" : general_infos,
                     "Solvers" : solvers
                    }
                }
        self.save_file_json(data)

    def export_csv(self) :
        data = []
        for solver_name, results in self.results.items() :
            data.append({
            **self.get_general_infos(),
            **self.get_solver_data(solver_name, results)
            })
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save Results", filter="CSV Files (*.csv)"
        )

        if file_path:
            with open(file_path, "w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=data[0].keys())
                writer.writeheader()
                writer.writerows(data)

            QMessageBox.information(
                self, "Information", "The results have correctly been saved"
            )


class GameResultsWindow(QDialog):
    def __init__(self, parent, secret, guesses, won, used_hints, settings):
        super().__init__(parent)

        self.parent = parent
        self.secret = secret
        self.guesses = guesses
        self.won = won
        self.used_hints = used_hints
        self.settings = settings

        result = "Won" if won else "Lost"
        self.setWindowTitle(f"Game Results - {result} in {len(guesses)} attempts")

        
        self.main_layout = QHBoxLayout()
        self.setLayout(self.main_layout)

        self.stats_layout = QVBoxLayout()

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)

        self.scroll_widget = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_widget)

        self.scroll_area.setWidget(self.scroll_widget)
        self.stats_layout.addWidget(self.scroll_area)

        self.results_layout = self.display_results()
        self.scroll_layout.addLayout(self.results_layout)

        self.btn_layout = QHBoxLayout()
        self.close_btn = QPushButton("Close")
        self.close_btn.clicked.connect(self.close)
        self.btn_layout.addWidget(self.close_btn)
        self.analyze_btn = QPushButton("Analyze Game")
        self.analyze_btn.clicked.connect(self.analyze)
        self.btn_layout.addWidget(self.analyze_btn)
        self.stats_layout.addLayout(self.btn_layout)
        
        self.game_graph_layout = QVBoxLayout()
        self.game_graph_layout.setSpacing(20)

        self.game_graph_title = QLabel("Played Game")
        self.game_graph_title.setAlignment(Qt.AlignCenter)
        self.game_graph_layout.addWidget(self.game_graph_title)

        board_row = QHBoxLayout()
        board_row.addStretch()
        board_row.addLayout(self.display_game())
        board_row.addStretch()
        self.game_graph_layout.addLayout(board_row)
        
        secret_layout = QHBoxLayout()
        secret_layout.addStretch()
        secret_label = QLabel("Secret combination : ")
        secret_layout.addWidget(secret_label)
        for i in range(len(self.secret)) :
            speg = QLabel()
            speg.setProperty("role", "peg")
            speg.setProperty("color", self.secret[i])
            secret_layout.addWidget(speg)
        secret_layout.addStretch()
        self.game_graph_layout.addLayout(secret_layout)
        self.game_graph_layout.addStretch()

        self.main_layout.addLayout(self.stats_layout, 1)
        self.main_layout.addLayout(self.game_graph_layout, 2)
        self.setMinimumSize(800, 500)

    def display_results(self) :
        layout = QVBoxLayout()
        title = QLabel("Game Stats")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        colors = QLabel(f"Number of colors :  \n{self.settings["nb_colors"]}")
        colors.setProperty("result", True)
        layout.addWidget(colors)

        length = QLabel(f"Code length :  \n{self.settings["length"]}")
        length.setProperty("result", True)
        layout.addWidget(length)

        repetitions = QLabel(f"Repetitions allowed :  \n{self.settings["repetitions"]}")
        repetitions.setProperty("result", True)
        layout.addWidget(repetitions)

        max_attempts = QLabel(f"Maximum number of attempts :  \n{self.settings["max_attempts"]}")
        max_attempts.setProperty("result", True)
        layout.addWidget(max_attempts)

        nb_guesses = QLabel(f"Number of guesses :  \n{len(self.guesses)}")
        nb_guesses.setProperty("result", True)
        layout.addWidget(nb_guesses)

        used_hints = QLabel(f"Used hints :  \n{self.used_hints}")
        used_hints.setProperty("result", True)
        layout.addWidget(used_hints)

        return layout

    def display_game(self) :
        board_layout = QGridLayout()
        board_layout.setContentsMargins(20, 0, 20, 0)
        #=====Attempts Labels=====#
        for i in range(self.settings["max_attempts"]) :
            guess = self.guesses[i] if i<len(self.guesses) else None
            if guess :
                feedback_list = ["black"] * guess["well_placed"] + ["white"] * guess["wrong_placed"]
            else :
                feedback_list = []
            for j in range(self.settings["length"]) :
                label = QLabel()
                label.setProperty("role", "peg")
                if guess :
                    label.setProperty("color", guess["colors"][j])
                board_layout.addWidget(label, i, j)
                board_layout.setColumnMinimumWidth(j, 70)
                
                feedback = QLabel()
                feedback.setProperty("role", "feedback")
                if j < len(feedback_list) :
                    feedback.setProperty("color", feedback_list[j])
                board_layout.addWidget(feedback, i, j+self.settings["length"])
                board_layout.setColumnMinimumWidth(j+self.settings["length"], 10)
        board_layout.setHorizontalSpacing(5)
        board_layout.setVerticalSpacing(5)
        return board_layout

    def analyze(self):
        QMessageBox.warning(self, "WIP", "Work in progress")