from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, 
                               QScrollArea, QDialog, QFileDialog, QMessageBox, QGridLayout, 
                               QGroupBox, QFormLayout, QProgressBar)
from PySide6.QtGui import Qt
from PySide6.QtCore import QThread
from mastermind_solver.worker import GameAnalyzer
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
        analyze_window = AnalyzeWindow(self.parent, self.settings, self.guesses, self.won)
        analyze_window.exec()

class AnalyzeWindow(QDialog):
    def __init__(self, parent, settings, guesses, won) :
        super().__init__(parent)

        self.parent = parent
        self.settings = settings
        self.guesses = guesses
        self.won = won
        
        self.setWindowTitle("Game Analysis")

        self.main_layout = QHBoxLayout()
        self.setLayout(self.main_layout)

        self.stats_layout = QVBoxLayout()
         
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area_widget = QWidget()
        self.scroll_area_layout = QVBoxLayout(self.scroll_area_widget)
        self.scroll_area.setWidget(self.scroll_area_widget)

        self.progress_label = QLabel("Analyzing game...")
        self.stats_layout.addWidget(self.progress_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.stats_layout.addWidget(self.progress_bar)

        self.average_entropy_label = QLabel("Average entropy: Waiting...")
        self.stats_layout.addWidget(self.average_entropy_label)

        self.btn_layout = QHBoxLayout()
        self.close_btn = QPushButton("Close")
        self.close_btn.clicked.connect(self.close)
        self.btn_layout.addWidget(self.close_btn)
        self.save_btn = QPushButton("Save Analysis")
        self.save_btn.clicked.connect(self.save_analysis)
        self.btn_layout.addWidget(self.save_btn)

        self.stats_layout.addWidget(self.scroll_area)
        self.stats_layout.addLayout(self.btn_layout)

        self.graphs_layout = QVBoxLayout()
        
        self.graph1_title = QLabel("Evolution of possibilities")
        self.graph1_title.setAlignment(Qt.AlignCenter)
        self.graphs_layout.addWidget(self.graph1_title)

        self.graph1 = pg.PlotWidget()
        self.graph1.setBackground(self.parent.plot_color())
        self.graph1.setLabel("left", "Number of possibilities")
        self.graph1.setLabel("bottom", "Number of guesses")
        self.graph1.showGrid(x=True, y=True, alpha=0.3)
        self.graphlegend1 = self.graph1.addLegend()
        self.graphs_layout.addWidget(self.graph1)

        self.graph2_title = QLabel("Entropy")
        self.graph2_title.setAlignment(Qt.AlignCenter)
        self.graphs_layout.addWidget(self.graph2_title)

        self.graph2 = pg.PlotWidget()
        self.graph2.setBackground(self.parent.plot_color())
        self.graph2.setLabel("left", "Entropy")
        self.graph2.setLabel("bottom", "Guess")
        self.graph2.showGrid(x=True, y=True, alpha=0.3)
        self.graphlegend2 = self.graph2.addLegend()
        self.graphs_layout.addWidget(self.graph2)

        self.main_layout.addLayout(self.stats_layout, 2)
        self.main_layout.addLayout(self.graphs_layout, 3)

        self.get_analysis()

    def save_analysis(self):
        QMessageBox.warning(self, "WIP", "Work in progress")

    def get_analysis(self) :
        self.close_btn.setEnabled(False)
        self.save_btn.setEnabled(False)

        self.thread = QThread()
        self.worker = GameAnalyzer(self.settings, self.guesses)
        self.worker.moveToThread(self.thread)

        self.thread.started.connect(self.worker.run)
        self.worker.progress.connect(self.update_percentage)
        self.worker.finished.connect(self.display_results)

        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)

        self.thread.start()

    def update_percentage(self, percentage):
        self.progress_bar.setValue(percentage)
        self.progress_label.setText(f"Analyzing game... {percentage}%")

    def display_results(self, guesses_analyzed, len_s, entropies, best_entropies, average_entropy):
        self.close_btn.setEnabled(True)
        self.save_btn.setEnabled(True)
        self.progress_bar.setValue(100)
        self.progress_label.setText("Analysis completed!")
        self.average_entropy_label.setText(f"Average entropy : {average_entropy}")
        for i in range(len(guesses_analyzed)) :
            guess_analysis = guesses_analyzed[i]
            gb = QGroupBox(f"Guess {i+1}")
            gb_layout = QFormLayout()
            gb.setLayout(gb_layout)

            guess = guess_analysis["colors"]
            entropy = guess_analysis["entropy"]
            best_guess = guess_analysis["best_guess"]
            best_guess_entropy = guess_analysis["best_guess_entropy"]
            quality = self.get_quality(entropy, best_guess_entropy, i == len(guesses_analyzed) - 1 and self.won)

            gb_layout.addRow("Guess : ", self.create_pegs(guess))
            gb_layout.addRow("Guess quality : ", QLabel(f"{quality}"))
            gb_layout.addRow("Guess entropy : ", QLabel(f"{entropy}"))
            gb_layout.addRow("Best guess : ", self.create_pegs(best_guess))

            self.scroll_area_layout.addWidget(gb)

        self.display_graph(len_s, self.graph1, "blue", "Player guess", self.graphlegend1)
        self.display_graph(entropies, self.graph2, "blue", "Player guess", self.graphlegend2)
        self.display_graph(best_entropies, self.graph2, "yellow", "Best guess", self.graphlegend2)

    def get_quality(self, entropy, best_guess_entropy, won):
        if won and entropy == 0:
            return 100.00
    
        if best_guess_entropy <= 0:
            return 0.0

        quality = (
            entropy / best_guess_entropy
        ) * 100

        return round(max(0.0, min(quality, 100.0)), 2)

    
    def display_graph(self, list, graph, color, element, legend) :
        x = [i for i in range(len(list))]
        y = list

        plot = graph.plot(
            x=x,
            y=y,
            pen=pg.mkPen(color, width=2),
            symbol="o",
            symbolSize=2
        )
        
        legend.addItem(plot, element)

    def create_pegs(self, colors):
        widget = QWidget()
        layout = QHBoxLayout(widget)

        for color in colors :
            peg = QLabel()
            peg.setProperty("role", "peg")
            peg.setProperty("color", color)
            layout.addWidget(peg)

        return widget