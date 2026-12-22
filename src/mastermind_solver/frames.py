from PySide6.QtWidgets import (QColorDialog, QFrame, QWidget, QHBoxLayout, QVBoxLayout, 
                               QLabel, QPushButton, QGroupBox, QComboBox, QSpinBox, 
                               QCheckBox, QFormLayout, QProgressBar, QScrollArea, QGridLayout, 
                               QMessageBox, QGraphicsOpacityEffect, QSlider, QTabWidget, QToolButton)
from PySide6.QtGui import Qt, QIcon, QFontDatabase, QFont
from PySide6.QtCore import QThread, QSize
from .dialogs import SimulationResultsWindow, ComparisonResultsWindow, GameResultsWindow
from .worker import Simulator, MastermindGame, start_worker, HintWorker
from .solvers.excluding_random_solver import launch_excluding_random_solver, EXCLUDING_RANDOM_SOLVER_DESCRIPTION
from .solvers.random_solver import launch_random_solver, RANDOM_SOLVER_DESCRIPTION
from .solvers.six_colors_solver import launch_six_colors_solver, SIX_COLORS_SOLVER_DESCRIPTION
from .solvers.excluding_six_colors_solver import launch_excluding_six_colors_solver, EXCLUDING_SIX_COLORS_SOLVER_DESCRIPTION
from .solvers.excluding_solver import launch_excluding_solver, EXCLUDING_SOLVER_DESCRIPTION
from .solvers.knuth_algorithm import launch_knuth_algorithm_solver, KNUTH_ALGORITHM_SOLVER_DESCRIPTION
from .solvers.entropy_solver import launch_entropy_solver, ENTROPY_SOLVER_DESCRIPTION
from .solvers.functions import color_list
from .config import find_path
from .history import save_entry, load_history, delete_entry, HistoryEntry
import json

DIFFICULTIES = {
    "easy" : {"length" : 4, "nb_colors" : 6, 
                "repetitions" : False, "max_attempts" : 12, "hints" : True, 
                "max_hints" : 5
    },
    "normal" : {"length" : 4, "nb_colors" : 6, 
                "repetitions" : True, "max_attempts" : 10, "hints" : True, 
                "max_hints" : 3
    },
    "difficult" : {"length" : 5, "nb_colors" : 8, 
                "repetitions" : True, "max_attempts" : 10, "hints" : False, 
                "max_hints" : 0
    }
}

SOLVER = {"Random Solver" : launch_random_solver,
            "Excluding Random Solver" : launch_excluding_random_solver,
            "Six Colors Solver" : launch_six_colors_solver,
            "Excluding Six Colors Solver" : launch_excluding_six_colors_solver,
            "Excluding Solver" : launch_excluding_solver,
            "Knuth Algorithm Solver" : launch_knuth_algorithm_solver,
            "Entropy Solver" : launch_entropy_solver
}

SOLVER_DESCRIPTION = {"Random Solver" : RANDOM_SOLVER_DESCRIPTION,
                    "Excluding Random Solver" : EXCLUDING_RANDOM_SOLVER_DESCRIPTION,
                    "Six Colors Solver" : SIX_COLORS_SOLVER_DESCRIPTION,
                    "Excluding Six Colors Solver" : EXCLUDING_SIX_COLORS_SOLVER_DESCRIPTION,
                    "Excluding Solver" : EXCLUDING_SOLVER_DESCRIPTION,
                    "Knuth Algorithm Solver" : KNUTH_ALGORITHM_SOLVER_DESCRIPTION,
                    "Entropy Solver" : ENTROPY_SOLVER_DESCRIPTION
}

FONT_SIZE = [10, 12, 14]

with open(find_path("Configurations/texts.json"), "r", encoding="UTF-8") as file :
    TEXTS = json.load(file)

class HomePageFrame(QWidget) :
    def __init__(self, parent, game_settings) :
        super().__init__(parent)
        self.parent = parent

        self.main_layout = QVBoxLayout()
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        self.setLayout(self.main_layout)

        self.title = QLabel("Mastermind Simulator")
        self.title.setProperty("title", True)
        self.title.setAlignment(Qt.AlignCenter)
        self.subtitle = QLabel("Play, simulate and compare strategies")
        self.subtitle.setProperty("sub-title", True)
        self.subtitle.setAlignment(Qt.AlignCenter)
        self.main_layout.addWidget(self.title)
        self.main_layout.addWidget(self.subtitle)
        self.pegs_layout = QHBoxLayout()
        self.pegs_layout.setContentsMargins(15, 20, 15, 15)
        self.pegs_layout.setSpacing(5)
        self.pegs_layout.addStretch()
        colors = [color_list[i] for i in range(game_settings["nb_colors"])]
        for color in colors :
            btn = QPushButton()
            btn.setFixedSize(25, 25)
            btn.setProperty("role", "palette")
            btn.setProperty("color", color)
            btn.setEnabled(False)
            self.pegs_layout.addWidget(btn)
        self.pegs_layout.addStretch()
        self.main_layout.addLayout(self.pegs_layout)

        self.gb_welcome = QGroupBox()
        self.gb_layout = QVBoxLayout(self.gb_welcome)
        self.description = QLabel("Discover, experiment and master the art of code breaking.")
        self.description.setAlignment(Qt.AlignCenter)
        self.gb_layout.addWidget(self.description)
        self.main_layout.addWidget(self.gb_welcome)

        self.cards_layout = QHBoxLayout()
        self.cards_layout.setSpacing(10)
        self.main_layout.addLayout(self.cards_layout)

        self.play_card = self.create_card("Play", "Challenge yourself and test your deduction skills.", "Start playing", self.parent.show_play)
        self.simulate_card = self.create_card("Simulate", "Experiment with algorithms and compare their performance.", "Run Simulation", self.parent.show_simulation)

        self.cards_layout.addWidget(self.play_card)
        self.cards_layout.addWidget(self.simulate_card)

        self.stats_layout = QHBoxLayout()
        self.stats_layout.setContentsMargins(15, 25, 15, 15)
        self.main_layout.addLayout(self.stats_layout)

        self.color_stat = self.create_stat(game_settings["nb_colors"], "Colors")
        self.stats_layout.addWidget(self.color_stat)
        self.stats_layout.addWidget(self.create_separator())
        self.pos_stat = self.create_stat(game_settings["length"], "Positions")
        self.stats_layout.addWidget(self.pos_stat)
        self.stats_layout.addWidget(self.create_separator())
        self.possibilities_stat = self.create_stat(game_settings["nb_colors"]**game_settings["length"], "Possibilities")
        self.stats_layout.addWidget(self.possibilities_stat)

        self.main_layout.addStretch()

    def create_card(self, title, description_text, btn_description, callback) :
        card = QGroupBox()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 20, 15, 15)
        layout.setSpacing(12)
        label = QLabel(title)
        label.setProperty("sub-title", True)
        label.setAlignment(Qt.AlignCenter)
        description = QLabel(description_text)
        description.setWordWrap(True)
        button = QPushButton(btn_description)
        button.clicked.connect(callback)
        layout.addWidget(label)
        layout.addWidget(description)
        layout.addWidget(button)
        return card

    def create_stat(self, value, description) :
        stat = QWidget()
        layout = QVBoxLayout(stat)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(5)
        value_label = QLabel(str(value))
        value_label.setAlignment(Qt.AlignCenter)
        description_label = QLabel(description)
        description_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(value_label)
        layout.addWidget(description_label)
        return stat

    def create_separator(self) :
        separator = QFrame()
        separator.setFrameShape(QFrame.VLine)
        return separator
        
class SimulationFrame(QWidget) :
    def __init__(self, parent, settings) :
        super().__init__(parent)
        self.parent = parent
        self.settings = settings

        self.main_layout = QVBoxLayout()
        self.setLayout(self.main_layout)
        #=========== Title ==========#
        #============================#
        self.title = QLabel("Simulation")
        self.title.setProperty("title", True)
        self.title.setAlignment(Qt.AlignCenter)
        self.main_layout.addWidget(self.title)

        #==========Simulation GB==========#
        #=================================#
        self.sim_settings_gb = QGroupBox("Simulation Settings")
        self.layout_sim_settings_gb = QFormLayout()
        self.sim_settings_gb.setLayout(self.layout_sim_settings_gb)
        self.main_layout.addWidget(self.sim_settings_gb)
        #=====Modele=====#
        self.modele_choice_cb = QComboBox()
        self.modele_choice_cb.addItems(SOLVER.keys())
        self.layout_sim_settings_gb.addRow("Modele : ", self.modele_choice_cb)
        #=====Nb sim=====#
        self.nb_simulations_sb = QSpinBox(maximum=9999, minimum=1, wrapping=True)
        self.layout_sim_settings_gb.addRow("Number of games : ", self.nb_simulations_sb)   
        #========== RESULT LAYOUT ==========#
        #====================================#
        self.result_layout = QHBoxLayout()
        self.main_layout.addLayout(self.result_layout)
        #===== LEFT PANEL =====#
        self.left_layout = QVBoxLayout()
        self.result_layout.addLayout(self.left_layout, 5)
        #==Results GB==#
        self.results_gb = QGroupBox("Basic Results")
        self.layout_results_gb = QVBoxLayout()
        self.layout_results_gb.setSpacing(15)
        self.results_gb.setLayout(self.layout_results_gb)
        self.left_layout.addWidget(self.results_gb)
        #Total Time#
        self.show_total_time_chb = QCheckBox("Show Total Time")
        self.show_total_time_chb.setChecked(True)
        self.layout_results_gb.addWidget(self.show_total_time_chb)
        #Average Time#
        self.show_average_time_chb = QCheckBox("Show Average Time")
        self.show_average_time_chb.setChecked(True)
        self.layout_results_gb.addWidget(self.show_average_time_chb)
        #Average guesses#
        self.show_average_guesses_chb = QCheckBox("Show Average Guesses")
        self.show_average_guesses_chb.setChecked(True)
        self.layout_results_gb.addWidget(self.show_average_guesses_chb)
        #Min Guesses#
        self.show_min_guesses_chb = QCheckBox("Show Minimum Guesses")
        self.show_min_guesses_chb.setChecked(True)
        self.layout_results_gb.addWidget(self.show_min_guesses_chb)
        #Max Guesses#
        self.show_max_guesses_chb = QCheckBox("Show Maximum Guesses")
        self.show_max_guesses_chb.setChecked(True)
        self.layout_results_gb.addWidget(self.show_max_guesses_chb)

        #===== SEPARATOR =====#
        self.separator = QFrame()
        self.separator.setFrameShape(QFrame.VLine)
        self.result_layout.addWidget(self.separator)

        #==== RIGHT PANEL =====#
        self.right_layout = QVBoxLayout()
        self.result_layout.addLayout(self.right_layout, 5)
        #==Results GB==#
        self.adv_results_gb = QGroupBox("Advanced Results")
        self.adv_layout_results_gb = QVBoxLayout()
        self.adv_layout_results_gb.setSpacing(15)
        self.adv_results_gb.setLayout(self.adv_layout_results_gb)
        self.right_layout.addWidget(self.adv_results_gb)
        #Median#
        self.median_chb = QCheckBox("Median")
        self.adv_layout_results_gb.addWidget(self.median_chb)
        #Quartiles#
        self.quartiles_chb = QCheckBox("Quartiles")
        self.adv_layout_results_gb.addWidget(self.quartiles_chb)
        #Interquartile Range#
        self.iqr_chb = QCheckBox("Interquartile Range")
        self.adv_layout_results_gb.addWidget(self.iqr_chb)
        #Standard Deviation#
        self.std_dev_chb = QCheckBox("Standard Deviation")
        self.adv_layout_results_gb.addWidget(self.std_dev_chb)
        #Variance#
        self.variance_chb = QCheckBox("Variance")
        self.adv_layout_results_gb.addWidget(self.variance_chb) 
        #Modele Distribution#
        self.modele_distribution_chb = QCheckBox("Modele Distribution Graph")
        self.adv_layout_results_gb.addWidget(self.modele_distribution_chb)
        #=====Progress Bar=====#
        self.progress_bar = QProgressBar(minimum=0, maximum=100, value=0, textVisible=True)
        self.main_layout.addWidget(self.progress_bar)
        #=====Simulation Btn=====#
        self.run_simulation_btn = QPushButton("Run Simulation")
        self.run_simulation_btn.clicked.connect(self.run_simulation)
        self.main_layout.addWidget(self.run_simulation_btn)

    def run_simulation(self) :
        self.parent.sidebar.enabled(False)
        #=====Disable basic simulation=====#
        self.run_simulation_btn.setEnabled(False)
        self.modele_choice_cb.setEnabled(False)
        self.nb_simulations_sb.setEnabled(False)
        self.show_total_time_chb.setEnabled(False)
        self.show_average_time_chb.setEnabled(False)
        self.show_average_guesses_chb.setEnabled(False)
        self.show_min_guesses_chb.setEnabled(False)
        self.show_max_guesses_chb.setEnabled(False)
        #=====Disable advanced simulation=====#
        self.median_chb.setEnabled(False)
        self.quartiles_chb.setEnabled(False)
        self.iqr_chb.setEnabled(False)
        self.std_dev_chb.setEnabled(False)
        self.variance_chb.setEnabled(False)
        self.modele_distribution_chb.setEnabled(False)

        self.nb_simulations = self.nb_simulations_sb.value()
        solver_name = self.modele_choice_cb.currentText()
        self.worker = Simulator([(solver_name, SOLVER[solver_name])], self.nb_simulations, self.settings)
        self.thread = start_worker(self, self.worker)
        
        self.worker.progress.connect(self.update_percentage)
        self.worker.failed.connect(self.failed_simulator)
        self.worker.finished.connect(self.display_results)

        self.thread.start()

    def failed_simulator(self, error):
        QMessageBox.critical(self, "Error", f"Error while simulating : {error}")

    def display_results(self, simulator_results) :
        display = {"total_time" : self.show_total_time_chb.isChecked(),
                   "average_time" : self.show_average_time_chb.isChecked(),
                   "average_guesses" : self.show_average_guesses_chb.isChecked(),
                   "min_guesses" : self.show_min_guesses_chb.isChecked(), 
                   "max_guesses" : self.show_max_guesses_chb.isChecked(),
                   "median" : self.median_chb.isChecked(),
                   "quartiles" : self.quartiles_chb.isChecked(),
                   "iqr" : self.iqr_chb.isChecked(),
                   "std_dev" : self.std_dev_chb.isChecked(),
                   "variance" : self.variance_chb.isChecked(),
                   "graph" : self.modele_distribution_chb.isChecked()}
        solver_name = next(iter(simulator_results))
        results = simulator_results[solver_name]

        save_entry("simulation", {"solver": solver_name, "results": results,
                                  "nb": self.nb_simulations, "display": display,
                                  "settings": dict(self.settings)})
        self.results_display = SimulationResultsWindow(self.parent, display, results, self.nb_simulations, solver_name, self.settings)
        self.results_display.exec()
        self.parent.sidebar.enabled(True)
        #=====Enable Basic Simulation=====#
        self.run_simulation_btn.setEnabled(True)
        self.modele_choice_cb.setEnabled(True)
        self.nb_simulations_sb.setEnabled(True)
        self.show_total_time_chb.setEnabled(True)
        self.show_average_time_chb.setEnabled(True)
        self.show_average_guesses_chb.setEnabled(True)
        self.show_min_guesses_chb.setEnabled(True)
        self.show_max_guesses_chb.setEnabled(True)
        #=====Enable advanced simulation=====#
        self.median_chb.setEnabled(True)
        self.quartiles_chb.setEnabled(True)
        self.iqr_chb.setEnabled(True)
        self.std_dev_chb.setEnabled(True)
        self.variance_chb.setEnabled(True)
        self.modele_distribution_chb.setEnabled(True)
        #=====Reset the progress bars=====#
        self.progress_bar.setValue(0)

    def update_percentage(self, _, percentage) :
        self.progress_bar.setValue(percentage)

class ComparisonFrame(QWidget) :
    def __init__(self, parent, settings) :
        super().__init__(parent)
        self.parent = parent
        self.settings = settings
        
        self.main_layout = QVBoxLayout()
        self.setLayout(self.main_layout)

        #=====Title=====#
        self.title = QLabel("Simulator Comparison")
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setProperty("title", True)
        #=====Comparison GB=====#
        self.comp_settings_gb = QGroupBox("Comparison Settings")
        self.comp_layout_settings_gb = QFormLayout()
        self.comp_settings_gb.setLayout(self.comp_layout_settings_gb)
        #==Nb sim==#
        self.nb_simulations_sb = QSpinBox(maximum=9999, minimum=1, wrapping=True)
        self.comp_layout_settings_gb.addRow("Number of games : ", self.nb_simulations_sb)
        #==Model Label==#
        self.models_label = QLabel("Choose models to compare : ")
        self.comp_layout_settings_gb.addRow(self.models_label)
        #==Model Scroll Area==#
        self.model_scroll_area = QScrollArea()
        self.model_scroll_area.setWidgetResizable(True)
        self.comp_layout_settings_gb.addRow(self.model_scroll_area)
        self.model_scroll_widget = QWidget()
        self.model_scroll_layout = QGridLayout(self.model_scroll_widget)
        self.model_scroll_area.setWidget(self.model_scroll_widget)
        counter = 0
        self.solver_checkboxes = {}
        for solver_name in SOLVER.keys() :
            solver_chb = QCheckBox(solver_name)
            solver_chb.setChecked(True)
            solver_chb.toggled.connect(self.chb_changed)
            self.solver_checkboxes[solver_name] = solver_chb
            self.model_scroll_layout.addWidget(solver_chb, counter%2, counter//2)
            counter +=1
        #=====Results GB=====#
        self.results_gb = QGroupBox("Results")
        self.layout_results_gb = QVBoxLayout()
        self.results_gb.setLayout(self.layout_results_gb)
        #==Scroll Area==#
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)

        self.scroll_widget = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_widget)
        self.scroll_layout.setSpacing(20)

        self.scroll_area.setWidget(self.scroll_widget)
        self.layout_results_gb.addWidget(self.scroll_area)
        #Total Time#
        self.total_time_chb = QCheckBox("Total Time")
        self.total_time_chb.setChecked(True)
        self.scroll_layout.addWidget(self.total_time_chb)
        #Average Time#
        self.average_time_chb = QCheckBox("Average Time")
        self.average_time_chb.setChecked(True)
        self.scroll_layout.addWidget(self.average_time_chb)
        #Average guesses#
        self.average_guesses_chb = QCheckBox("Average Guesses")
        self.average_guesses_chb.setChecked(True)
        self.scroll_layout.addWidget(self.average_guesses_chb)
        #Min Guesses#
        self.min_guesses_chb = QCheckBox("Minimum Guesses")
        self.min_guesses_chb.setChecked(True)
        self.scroll_layout.addWidget(self.min_guesses_chb)
        #Max Guesses#
        self.max_guesses_chb = QCheckBox("Maximum Guesses")
        self.max_guesses_chb.setChecked(True)
        self.scroll_layout.addWidget(self.max_guesses_chb)
        #Median#
        self.median_chb = QCheckBox("Median")
        self.median_chb.setChecked(True)
        self.scroll_layout.addWidget(self.median_chb)
        #Quartiles#
        self.quartiles_chb = QCheckBox("Quartiles")
        self.quartiles_chb.setChecked(True)
        self.scroll_layout.addWidget(self.quartiles_chb)
        #Interquartile Range#
        self.iqr_chb = QCheckBox("Interquartile Range")
        self.iqr_chb.setChecked(True)
        self.scroll_layout.addWidget(self.iqr_chb)
        #Standard Deviation#
        self.std_dev_chb = QCheckBox("Standard Deviation")
        self.std_dev_chb.setChecked(True)
        self.scroll_layout.addWidget(self.std_dev_chb)
        #Variance#
        self.variance_chb = QCheckBox("Variance")
        self.variance_chb.setChecked(True)
        self.scroll_layout.addWidget(self.variance_chb)
        #Modele Distribution#
        self.modele_distribution_chb = QCheckBox("Modele Distribution Graph") 
        self.modele_distribution_chb.setChecked(True)   
        self.scroll_layout.addWidget(self.modele_distribution_chb)
        #=====Simulation Btn=====#
        self.run_comp_btn = QPushButton("Run Comparison")
        self.run_comp_btn.clicked.connect(self.run_comparison)

        self.main_layout.addWidget(self.title)
        self.main_layout.addWidget(self.comp_settings_gb)
        self.main_layout.addWidget(self.results_gb)
        self.main_layout.addWidget(self.run_comp_btn)

    def chb_changed(self) :
        sender = self.sender()
        if not sender.isChecked() : 
            nb_checked = sum(chb.isChecked() for chb in self.solver_checkboxes.values())
            if nb_checked < 2 :
                sender.setChecked(True)

    def run_comparison(self):
        self.parent.sidebar.enabled(False)
        self.nb_simulations_sb.setEnabled(False)
        for chb in self.solver_checkboxes.values() :
            chb.setEnabled(False)
        self.total_time_chb.setEnabled(False)
        self.average_time_chb.setEnabled(False)
        self.average_guesses_chb.setEnabled(False)
        self.min_guesses_chb.setEnabled(False)
        self.max_guesses_chb.setEnabled(False)
        self.median_chb.setEnabled(False)
        self.quartiles_chb.setEnabled(False)
        self.iqr_chb.setEnabled(False)
        self.std_dev_chb.setEnabled(False)
        self.variance_chb.setEnabled(False)
        self.modele_distribution_chb.setEnabled(False)
        self.run_comp_btn.setEnabled(False)
        self.nb_simulations = self.nb_simulations_sb.value()

        selected_solver = [(name, SOLVER[name]) for name, checkbox in self.solver_checkboxes.items() if checkbox.isChecked()]
        self.progress_bars = {}

        self.probar_scroll_area = QScrollArea()
        self.probar_scroll_area.setWidgetResizable(True)
        self.probar_scroll_widget = QWidget()
        self.probar_scroll_layout = QFormLayout(self.probar_scroll_widget)
        self.probar_scroll_area.setWidget(self.probar_scroll_widget)
        self.main_layout.addWidget(self.probar_scroll_area)
        
        self.worker = Simulator(selected_solver, self.nb_simulations, self.settings)
        self.sim_thread = start_worker(self, self.worker)
        self.worker.progress.connect(self.update_percentage)
        self.worker.failed.connect(self.failed_simulator)
        self.worker.finished.connect(self.all_simulations_finished)
        self.sim_thread.start()
        for solver_name, solver in selected_solver :
            progress_bar = QProgressBar()
            progress_bar.setRange(0, 100)
            
            self.progress_bars[solver_name] = progress_bar
            self.probar_scroll_layout.addRow(solver_name, progress_bar)

    def update_percentage(self, solver_name, percentage):
        self.progress_bars[solver_name].setValue(percentage)

    def failed_simulator(self, error):
        QMessageBox.critical(self, "Error", f"Error while simulating : {error}")

    def all_simulations_finished(self, results):
        display = {"total_time" : self.total_time_chb.isChecked(),
                   "average_time" : self.average_time_chb.isChecked(),
                   "average_guesses" : self.average_guesses_chb.isChecked(),
                   "min_guesses" : self.min_guesses_chb.isChecked(),
                   "max_guesses" : self.max_guesses_chb.isChecked(),
                   "median" : self.median_chb.isChecked(),
                   "quartiles" : self.quartiles_chb.isChecked(),
                   "iqr" : self.iqr_chb.isChecked(),
                   "std_dev" : self.std_dev_chb.isChecked(),
                   "variance" : self.variance_chb.isChecked(),
                   "graph" : self.modele_distribution_chb.isChecked()
        }
        save_entry("comparison", {"results": results, "nb": self.nb_simulations,
                          "display": display, "settings": dict(self.settings)})
        self.results_display = ComparisonResultsWindow(self.parent, display, results, self.nb_simulations, self.settings)
        self.results_display.exec()
        self.parent.sidebar.enabled(True)
        #=====Enable Comparison=====#
        self.nb_simulations_sb.setEnabled(True)
        for chb in self.solver_checkboxes.values() :
            chb.setEnabled(True)
        self.total_time_chb.setEnabled(True)
        self.average_time_chb.setEnabled(True)
        self.average_guesses_chb.setEnabled(True)
        self.min_guesses_chb.setEnabled(True)
        self.max_guesses_chb.setEnabled(True)
        self.median_chb.setEnabled(True)
        self.quartiles_chb.setEnabled(True)
        self.iqr_chb.setEnabled(True)
        self.std_dev_chb.setEnabled(True)
        self.variance_chb.setEnabled(True)
        self.modele_distribution_chb.setEnabled(True)
        self.run_comp_btn.setEnabled(True)
        self.main_layout.removeWidget(self.probar_scroll_area)
        self.probar_scroll_area.deleteLater()       

class PlayFrame(QWidget) :
    def __init__(self, parent, settings) :
        super().__init__(parent)
        self.parent = parent
        self.settings = settings
        self.guesses = []
        self.used_hints = 0

        self.main_layout = QVBoxLayout()
        self.setLayout(self.main_layout)
        
        #========== TITLE ==========#
        #===========================#
        self.title = QLabel("Mastermind Game")
        self.title.setMaximumHeight(100)
        self.title.setProperty("title", True)
        self.title.setAlignment(Qt.AlignCenter)
        self.main_layout.addWidget(self.title)

        #========== BOARD LAYOUT =========#
        #================================#
        self.board_layout = QGridLayout()
        self.board_layout.setContentsMargins(100, 0, 100, 0)
        self.main_layout.addLayout(self.board_layout)
        #=====Attempts Labels=====#
        self.pegs = {}
        for i in range(self.settings["max_attempts"]) :
            for j in range(self.settings["length"]) :
                label = QLabel()
                label.setProperty("role", "peg")
                self.pegs[(i, j)] = label
                self.board_layout.addWidget(label, i, j)
                self.board_layout.setColumnMinimumWidth(j, 70)
        #=====Feedback Labels=====#
        self.feedback_pegs = {}
        for i in range(self.settings["max_attempts"]) :
            for j in range(self.settings["length"]) :
                label = QLabel()
                label.setProperty("role", "feedback")
                self.feedback_pegs[(i, j)] = label
                self.board_layout.addWidget(label, i, j+self.settings["length"])
                self.board_layout.setColumnMinimumWidth(j+self.settings["length"], 10)
        #========== PALETTE LAYOUT ==========#
        #====================================#
        self.palette_layout = QHBoxLayout()
        self.main_layout.addLayout(self.palette_layout)
        self.palette_layout.addStretch()
        #==Buttons==#
        self.colors = [color_list[i] for i in range(self.settings["nb_colors"])]
        self.color_btns = []
        for color in self.colors :
            btn = QPushButton()
            btn.setFixedSize(25, 25)
            btn.setProperty("role", "palette")
            btn.setProperty("color", color)
            btn.clicked.connect(lambda checked=False, color=color : self.color_button_clicked(color))
            self.color_btns.append(btn)
            self.palette_layout.addWidget(btn)
        self.cancel_btn = QPushButton()
        self.cancel_btn.setIcon(QIcon(":/Icons/cancel.png"))
        self.cancel_btn.setIconSize(QSize(25, 25))
        self.cancel_btn.setProperty("role", "cancel")
        self.cancel_btn.clicked.connect(self.cancel_button_clicked)
        self.palette_layout.addWidget(self.cancel_btn)
        self.palette_layout.addStretch()
        #==Check==#
        self.check_layout = QHBoxLayout()
        self.check_layout.addStretch()

        self.check_btn = QPushButton("Check")
        self.check_btn.setFixedWidth(200)
        self.check_btn.clicked.connect(self.check_button_clicked)
        self.check_layout.addWidget(self.check_btn)
        self.check_layout.addStretch()
        self.new_btn = QPushButton("New Game")
        self.new_btn.setFixedWidth(150)
        self.new_btn.clicked.connect(self.new_button_clicked)
        self.check_layout.addWidget(self.new_btn)
        self.hint_btn = QPushButton(f"Hint ({self.settings["max_hints"]})")
        self.hint_btn.setFixedWidth(100)
        if self.settings["hints"] :
            self.hint_btn.clicked.connect(self.hint_button_clicked)
            self.check_layout.addWidget(self.hint_btn)

        self.main_layout.addLayout(self.check_layout)

        #========== GAME ==========#
        #==========================#
        self.game = MastermindGame(self.settings)
        self.current_row = 0

    def color_button_clicked(self, color) :
        if self.game.add_color(color) : 
            column = len(self.game.current_guess) -1
            peg = self.pegs[(self.current_row, column)]
            peg.setProperty("color", color)
            peg.setGraphicsEffect(None)
            peg.style().unpolish(peg)
            peg.style().polish(peg)
            peg.update()

    def cancel_button_clicked(self) :
        if self.game.remove_color() :
            column = len(self.game.current_guess)
            peg = self.pegs[(self.current_row, column)]

            opacity_effect = QGraphicsOpacityEffect(peg)
            opacity_effect.setOpacity(0.5)
            peg.setGraphicsEffect(opacity_effect)

            peg.style().unpolish(peg)
            peg.style().polish(peg)
            peg.update()

    def check_button_clicked(self) :
        results = self.game.check()
        if results == None :
            return
        well_and_wrong_placed, won = results
        well_placed, wrong_placed = well_and_wrong_placed
        self.guesses.append({"colors": list(self.game.current_guess),
                             "well_placed": well_placed,
                             "wrong_placed": wrong_placed,
                             })

        self.display_feedback(well_placed, wrong_placed)
        if won :
            self.end_game(True)
            return
        self.current_row += 1
        self.game.current_guess = []

        if self.current_row >= self.game.max_attempts :
            self.end_game(False)

    def display_feedback(self, well_placed, wrong_placed) :
        for i in range(well_placed) :
            label = self.feedback_pegs[(self.current_row, i)]
            label.setProperty("color","black")
            label.style().unpolish(label)
            label.style().polish(label)
            label.update()
        for i in range(wrong_placed) :
            label = self.feedback_pegs[(self.current_row, i+well_placed)]
            label.setProperty("color", "white")
            label.style().unpolish(label)
            label.style().polish(label)
            label.update()

    def end_game(self, won) :
        save_entry("game", {"secret": self.game.secret_combination,
                    "guesses": self.guesses, "won": won, "used_hints" : self.used_hints, "settings" : self.settings})
        if won:
            QMessageBox.information(
                self,
                "Congrats",
                "You won!"
            )
        else:
            QMessageBox.information(
                self,
                "Game Over",
                f"You lost!\nThe code was: {' '.join(self.game.secret_combination)}"
            )

        self.check_btn.setEnabled(False)

        for btn in self.color_btns:
            btn.setEnabled(False)

        self.cancel_btn.setEnabled(False)
        self.hint_btn.setEnabled(False)

    def new_button_clicked(self) :
        self.guesses = []
        self.used_hints = 0
        self.game = MastermindGame(self.settings)
        self.current_row = 0

        for peg in self.pegs.values() :
            peg.setProperty("color", "")
            peg.setGraphicsEffect(None)
            peg.style().unpolish(peg)
            peg.style().polish(peg)
            peg.update()

        for peg in self.feedback_pegs.values() :
            peg.setProperty("color", "")
            peg.style().unpolish(peg)
            peg.style().polish(peg)
            peg.update()

        self.check_btn.setEnabled(True)

        for btn in self.color_btns:
            btn.setEnabled(True)

        self.cancel_btn.setEnabled(True)
        self.hint_btn.setText(f"Hint ({self.settings["max_hints"]})")
        self.hint_btn.setEnabled(True)

    def hint_button_clicked(self) :  
        self.set_waiting(True)
        self.hint_worker = HintWorker(self.game)
        self.hint_thread = start_worker(self, self.hint_worker)
        self.hint_worker.finished.connect(self.show_hint)
        self.hint_worker.failed.connect(self.hint_failed)
        self.hint_thread.start()

    def show_hint(self, best_guess, hints_left):
        self.set_waiting(False)
        self.game.current_guess = []
        self.used_hints += 1

        for i in range(len(best_guess)) :
            label = self.pegs[(self.current_row, i)]
            label.setProperty("color", best_guess[i])

            label.style().unpolish(label)
            label.style().polish(label)
            label.update()
            opacity_effect = QGraphicsOpacityEffect(label) 
            opacity_effect.setOpacity(0.5) 
            label.setGraphicsEffect(opacity_effect)
        if hints_left <= 0:
            self.hint_btn.setText("Hint")
            self.hint_btn.setEnabled(False)
        else :
            self.hint_btn.setText(f"Hint ({hints_left})")

    def hint_failed(self):
        QMessageBox.critical(self, "Error", "Could not provide any hint")

    def set_waiting(self, waiting):
        self.parent.sidebar.enabled(not waiting)
        for button in [self.check_btn, self.cancel_btn, self.new_btn,
                   self.hint_btn, *self.color_btns]:
            button.setEnabled(not waiting)


class SettingsFrame(QWidget) :
    def __init__(self, parent, game_settings, simulation_settings, app_settings) :
        super().__init__(parent)

        self.parent = parent
        self.game_settings = game_settings
        self.simulation_settings = simulation_settings
        self.app_settings = app_settings

        self.main_layout = QVBoxLayout()
        self.setLayout(self.main_layout)

        #========== SETTINGS ==========#
        #==============================#
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area_widget = QWidget()
        self.scroll_area_layout = QVBoxLayout(self.scroll_area_widget)
        self.scroll_area.setWidget(self.scroll_area_widget)
        self.main_layout.addWidget(self.scroll_area)
        #=====Game settings=====#
        self.game_stgs_gb = QGroupBox("Game Settings")
        self.game_stgs_layout = QFormLayout()
        self.game_stgs_gb.setLayout(self.game_stgs_layout)
        self.scroll_area_layout.addWidget(self.game_stgs_gb)
        #==Difficulty Combobox==#
        self.difficulty_cb = QComboBox()
        self.difficulty_cb.addItems(["easy", "normal", "difficult", "custom"])
        self.difficulty_cb.activated.connect(self.difficulty_changed)
        self.game_stgs_layout.addRow("Difficulty : ", self.difficulty_cb)
        #==Code length==#
        self.code_length_sb = QSpinBox(maximum=6, minimum=3, wrapping=True)
        self.game_stgs_layout.addRow("Code length : ", self.code_length_sb)
        #==Color number==#
        self.color_number_sb = QSpinBox(maximum=8, minimum=3, wrapping=True)
        self.color_number_sb.valueChanged.connect(self.validate_combination)
        self.game_stgs_layout.addRow("Number of colors : ", self.color_number_sb)
        #==Repetitions==#
        self.repetitions_chb = QCheckBox()
        self.repetitions_chb.toggled.connect(self.validate_combination)
        self.game_stgs_layout.addRow("Repetitions : ", self.repetitions_chb)
        #==Max attempts==#
        self.max_attempts_sb = QSpinBox(maximum=15, minimum=6, wrapping=True)
        self.game_stgs_layout.addRow("Maximum number of attempts : ", self.max_attempts_sb)
        #==Hints==#
        self.hints_chb = QCheckBox()
        self.game_stgs_layout.addRow("Enable Hints* : ", self.hints_chb)
        #==Hints number==#
        self.hint_number_sb = QSpinBox(maximum=5, minimum=1)
        self.game_stgs_layout.addRow("Number of hints : ", self.hint_number_sb)
        #==Hint advice==#
        self.hint_advice = QLabel("* To provide a hint, the programme uses an algorithm based on entropy. " \
        "As this algorithm requires a great deal of computing power, " \
        "it is strongly recommended that you do not use hints to find combinations with more than 4 elements.")
        self.hint_advice.setProperty("role", "description")
        self.hint_advice.setWordWrap(True)
        self.game_stgs_layout.addRow(self.hint_advice)

        self.load_game_settings()

        #=====Simulation Settings=====#
        self.sim_stgs_gb = QGroupBox("Simulation and Comparison Settings")
        self.sim_stgs_layout = QFormLayout()
        self.sim_stgs_gb.setLayout(self.sim_stgs_layout)
        self.scroll_area_layout.addWidget(self.sim_stgs_gb)
        #==Code length==#
        self.sim_code_length_sb = QSpinBox(maximum=6, minimum=3, wrapping=True)
        self.sim_stgs_layout.addRow("Code length : ", self.sim_code_length_sb)
        #==Color number==#
        self.sim_color_number_sb = QSpinBox(maximum=8, minimum=3, wrapping=True)
        self.sim_color_number_sb.valueChanged.connect(self.validate_simulation_combination)
        self.sim_stgs_layout.addRow("Number of colors : ", self.sim_color_number_sb)
        #==Repetitions==#
        self.sim_repetitions_chb = QCheckBox()
        self.sim_repetitions_chb.toggled.connect(self.validate_simulation_combination)
        self.sim_stgs_layout.addRow("Repetitions : ", self.sim_repetitions_chb)
        #==Decimals==#
        self.decimals_sb = QSpinBox(maximum=19, minimum=0, wrapping=True)
        self.sim_stgs_layout.addRow("Number of decimals in the results : ", self.decimals_sb)
        #==Save format==#
        self.file_format_cb = QComboBox()
        self.file_format_cb.addItems([".json", ".csv"])
        self.sim_stgs_layout.addRow("Results file format : ", self.file_format_cb)
        #==Seed Chb==#
        self.seed_chb = QCheckBox()
        self.seed_chb.toggled.connect(self.seed_chb_changed)
        self.sim_stgs_layout.addRow("Use seed : ", self.seed_chb)
        #==Seed Sb==#
        self.seed_sb = QSpinBox(minimum=1, maximum=10**6)
        self.sim_stgs_layout.addRow("Seed : ", self.seed_sb)

        self.load_simulation_settings()

        #=====App Settings=====#
        self.app_stgs_gb = QGroupBox("Application Settings")
        self.app_stgs_layout = QFormLayout()
        self.app_stgs_gb.setLayout(self.app_stgs_layout)
        self.scroll_area_layout.addWidget(self.app_stgs_gb)
        #==Style==#
        self.style_cb = QComboBox()
        self.style_cb.addItems(["light", "dark"])
        self.style_cb.activated.connect(self.style_changed)
        self.app_stgs_layout.addRow("Application Style : ", self.style_cb)
        #==Main Color==#
        self.color_btn = QPushButton("Pick Color")
        self.color_btn.setFixedSize(25, 25)
        self.color_btn.clicked.connect(self.choose_main_color)
        self.app_stgs_layout.addRow("Main Color : ", self.color_btn)
        #==Font Family==#
        self.font_cb = QComboBox()
        self.font_cb.addItems(QFontDatabase.families())
        self.font_cb.activated.connect(self.update_demo)
        self.app_stgs_layout.addRow("Font Family : ", self.font_cb)
        #==Font size==#
        self.font_size_slider = QSlider(Qt.Horizontal,self)
        self.font_size_slider.setMinimum(0)
        self.font_size_slider.setMaximum(2)
        self.font_size_slider.valueChanged.connect(self.update_demo)
        self.app_stgs_layout.addRow("Font Size :", self.font_size_slider)
        #==Font demo==#
        self.font_demo = QLabel("This is a font demo")
        self.app_stgs_layout.addRow("", self.font_demo)
        #==Apply Button==#
        self.apply_btn = QPushButton("Apply Font")
        self.apply_btn.clicked.connect(self.apply_font)
        self.app_stgs_layout.addRow(self.apply_btn)
        
        self.save_btn = QPushButton("Save and Back to Home page")
        self.save_btn.clicked.connect(self.save_and_back)
        self.main_layout.addWidget(self.save_btn)

        self.load_app_settings()

    def load_game_settings(self, difficulty=None) :
        difficulty = difficulty or self.game_settings["difficulty"]
        self.difficulty_cb.setCurrentText(difficulty)
        if difficulty != "custom" :
            difficulty_settings = DIFFICULTIES[difficulty]
            self.code_length_sb.setValue(difficulty_settings["length"])
            self.code_length_sb.setEnabled(False)

            self.color_number_sb.setValue(difficulty_settings["nb_colors"])
            self.color_number_sb.setEnabled(False)

            self.repetitions_chb.setChecked(difficulty_settings["repetitions"])
            self.repetitions_chb.setEnabled(False)

            self.max_attempts_sb.setValue(difficulty_settings["max_attempts"])
            self.max_attempts_sb.setEnabled(False)
            
            self.hints_chb.setChecked(difficulty_settings["hints"])
            self.hints_chb.setEnabled(False)
            
            self.hint_number_sb.setValue(difficulty_settings["max_hints"])
            self.hint_number_sb.setEnabled(False)
        else :
            self.code_length_sb.setValue(self.game_settings["length"])
            self.code_length_sb.setEnabled(True)

            self.color_number_sb.setValue(self.game_settings["nb_colors"])
            self.color_number_sb.setEnabled(True)

            self.repetitions_chb.setChecked(self.game_settings["repetitions"])
            self.repetitions_chb.setEnabled(True)

            self.max_attempts_sb.setValue(self.game_settings["max_attempts"])
            self.max_attempts_sb.setEnabled(True)
            
            self.hints_chb.setChecked(self.game_settings["hints"])
            self.hints_chb.setEnabled(True)
            
            self.hint_number_sb.setValue(self.game_settings["max_hints"])
            self.hint_number_sb.setEnabled(True)
        self.validate_combination()

    def difficulty_changed(self) :
        difficulty = self.difficulty_cb.currentText()
        self.load_game_settings(difficulty)

    def save_game_settings(self):
        self.game_settings["difficulty"] = self.difficulty_cb.currentText()
        self.game_settings["length"] = self.code_length_sb.value()
        self.game_settings["nb_colors"] = self.color_number_sb.value()
        self.game_settings["repetitions"] = self.repetitions_chb.isChecked()
        self.game_settings["max_attempts"] = self.max_attempts_sb.value()
        self.game_settings["hints"] = self.hints_chb.isChecked()
        self.game_settings["max_hints"] = self.hint_number_sb.value()

    def load_simulation_settings(self) :
        self.sim_code_length_sb.setValue(self.simulation_settings["length"])
        self.sim_color_number_sb.setValue(self.simulation_settings["nb_colors"])
        self.sim_repetitions_chb.setChecked(self.simulation_settings["repetitions"])
        self.decimals_sb.setValue(self.simulation_settings["decimal"])
        self.file_format_cb.setCurrentText(self.simulation_settings["save_format"])
        self.seed_chb.setChecked(self.simulation_settings["seed_bool"])
        self.seed_sb.setValue(self.simulation_settings["seed"])
        if not self.seed_chb.isChecked() :
            self.seed_sb.setEnabled(False)
        self.validate_simulation_combination()

    def seed_chb_changed(self) :
        sender = self.sender()
        if sender.isChecked():
            self.seed_sb.setEnabled(True)
        else :
            self.seed_sb.setEnabled(False)

    def save_simulation_settings(self) :
        self.simulation_settings["length"] = self.sim_code_length_sb.value()
        self.simulation_settings["nb_colors"] = self.sim_color_number_sb.value()
        self.simulation_settings["repetitions"] = self.sim_repetitions_chb.isChecked()
        self.simulation_settings["decimal"] = self.decimals_sb.value()
        self.simulation_settings["save_format"] = self.file_format_cb.currentText()
        self.simulation_settings["seed_bool"] = self.seed_chb.isChecked()
        self.simulation_settings["seed"] = self.seed_sb.value()

    def load_app_settings(self) :
        self.style_cb.setCurrentText(self.app_settings["style"])
        self.font_cb.setCurrentText(self.app_settings["font-family"])
        self.font_size_slider.setValue(FONT_SIZE.index(self.app_settings["font-size"]))

    def style_changed(self) :
        self.app_settings["style"] = self.style_cb.currentText()
        self.parent.apply_style()

    def choose_main_color(self) :
        color = QColorDialog.getColor()
        if color.isValid() :
            self.app_settings["primary-color"] = color.name()
            self.parent.apply_style()

    def update_demo(self) :
        self.font_demo.setFont(QFont(self.font_cb.currentText(), FONT_SIZE[self.font_size_slider.value()]))

    def apply_font(self) :
        self.app_settings["font-family"] = self.font_cb.currentText()
        self.app_settings["font-size"] = FONT_SIZE[self.font_size_slider.value()]
        self.parent.apply_font()

    def save_and_back(self) :
        self.save_game_settings()
        self.save_simulation_settings()
        self.parent.save_settings()
        self.parent.show_home()

    def validate_combination(self):
        if self.repetitions_chb.isChecked():
            self.code_length_sb.setMaximum(6)
        else:
            self.code_length_sb.setMaximum(min(self.color_number_sb.value(), 6))

    def validate_simulation_combination(self):
        if self.sim_repetitions_chb.isChecked():
            self.sim_code_length_sb.setMaximum(6)
        else:
            self.sim_code_length_sb.setMaximum(min(self.sim_color_number_sb.value(), 6))

class InformationFrame(QWidget) :
    def __init__(self, parent) :
        super().__init__(parent)

        self.parent = parent
        
        self.main_layout = QVBoxLayout()
        self.setLayout(self.main_layout)
        
        #========== TAB WIDGET ==========#
        #================================#
        self.tab_widget = QTabWidget(movable=False, tabsClosable=False)
        self.main_layout.addWidget(self.tab_widget)


        #========== RULES TAB ==========#
        self.scroll_area_rules = QScrollArea()
        self.scroll_area_rules.setWidgetResizable(True)
        
        self.scroll_area_rules_widget = QWidget()
        self.scroll_area_rules_layout = QVBoxLayout(self.scroll_area_rules_widget)

        self.scroll_area_rules.setWidget(self.scroll_area_rules_widget)
        self.tab_widget.addTab(self.scroll_area_rules, "Mastermind Rules")

        #===== Objective =====#
        self.objective_gb = self.create_gb("objective")
        self.scroll_area_rules_layout.addWidget(self.objective_gb)

        #===== How to Play =====#
        self.how_to_play_gb = self.create_gb("how_to_play")
        self.scroll_area_rules_layout.addWidget(self.how_to_play_gb)

        #===== Winning and Losing =====#
        self.win_lose_gb = self.create_gb("win_lose")
        self.scroll_area_rules_layout.addWidget(self.win_lose_gb)

        #========== Game Settings Tab==========#
        self.scroll_area_settings = QScrollArea()
        self.scroll_area_settings.setWidgetResizable(True)
        
        self.scroll_area_settings_widget = QWidget()
        self.scroll_area_settings_layout = QVBoxLayout(self.scroll_area_settings_widget)

        self.scroll_area_settings.setWidget(self.scroll_area_settings_widget)
        self.tab_widget.addTab(self.scroll_area_settings, "Game Settings")

        self.game_settings_gb = self.create_gb("game_settings")
        self.scroll_area_settings_layout.addWidget(self.game_settings_gb)

        self.game_modes_title, self.game_modes_text = self.create_description("game_modes")
        self.scroll_area_settings_layout.addWidget(self.game_modes_title)
        self.scroll_area_settings_layout.addWidget(self.game_modes_text)

        self.code_length_title, self.code_length_text = self.create_description("code_length")
        self.scroll_area_settings_layout.addWidget(self.code_length_title)
        self.scroll_area_settings_layout.addWidget(self.code_length_text)

        self.number_of_colors_title, self.number_of_colors_text = self.create_description("number_of_colors")
        self.scroll_area_settings_layout.addWidget(self.number_of_colors_title)
        self.scroll_area_settings_layout.addWidget(self.number_of_colors_text)

        self.repetition_title, self.repetition_text = self.create_description("repetition")
        self.scroll_area_settings_layout.addWidget(self.repetition_title)
        self.scroll_area_settings_layout.addWidget(self.repetition_text)
        
        self.maximum_attempts_title, self.maximum_attempts_text = self.create_description("maximum_attempts")
        self.scroll_area_settings_layout.addWidget(self.maximum_attempts_title)
        self.scroll_area_settings_layout.addWidget(self.maximum_attempts_text)
        
        self.hints_title, self.hints_text = self.create_description("hints")
        self.scroll_area_settings_layout.addWidget(self.hints_title)
        self.scroll_area_settings_layout.addWidget(self.hints_text)

        self.scroll_area_settings_layout.addStretch()
        #========== Solvers Tab ==========#
        self.scroll_area_solvers = QScrollArea()
        self.scroll_area_solvers.setWidgetResizable(True)

        self.scroll_area_solvers_widget = QWidget()
        self.scroll_area_solvers_layout = QVBoxLayout(self.scroll_area_solvers_widget)

        self.scroll_area_solvers.setWidget(self.scroll_area_solvers_widget)
        self.tab_widget.addTab(self.scroll_area_solvers, "Solvers")
        
        for solver_name, description in SOLVER_DESCRIPTION.items() :
            title, label = self.create_description(solver_name, description)
            self.scroll_area_solvers_layout.addWidget(title)
            self.scroll_area_solvers_layout.addWidget(label)
            
        self.scroll_area_solvers_layout.addStretch()
    
    def toggle(self, checked) :
        sender = self.sender()
        label = sender.property("description_text")
        label.setVisible(checked)
        sender.setArrowType(Qt.DownArrow if checked else Qt.RightArrow)

    def create_gb(self, category) :
        gb = QGroupBox(TEXTS[category]["title"])
        gb_layout = QVBoxLayout(gb)
        text = QLabel(TEXTS[category]["text"])
        text.setWordWrap(True)
        gb_layout.addWidget(text)
        return gb

    def create_description(self, category, description=None) :
        if not description :
            description = TEXTS[category]["text"]
            header = TEXTS[category]["title"]
        else :
            header = category
        title = QToolButton()
        title.setText(header)
        title.setCheckable(True)
        title.setChecked(False)
        title.setArrowType(Qt.RightArrow)
        title.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
            
        label = QLabel(description)
        label.setProperty("text_description", True)
        label.setWordWrap(True)
        label.setVisible(False)

        title.clicked.connect(self.toggle)
        title.setProperty("description_text", label)

        return title, label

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
        self.entries = load_history()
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
            delete_entry(entry)
        except OSError as error:
            QMessageBox.warning(self, "Error", f"Unable to delete the entry:\n{error}")
            return

        self.parent.show_history()