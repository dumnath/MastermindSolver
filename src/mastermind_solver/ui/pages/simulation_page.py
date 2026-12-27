from PySide6.QtWidgets import (QFrame, QWidget, QHBoxLayout, QVBoxLayout, 
                               QLabel, QPushButton, QGroupBox, QComboBox, QSpinBox, 
                               QFormLayout, QProgressBar, QMessageBox)
from PySide6.QtCore import Qt
from mastermind_solver.ui.dialogs import SimulationResultsWindow
from mastermind_solver.workers import Simulator, start_worker
from mastermind_solver.core.history_store import save_entry
from mastermind_solver.solvers import SOLVERS
from mastermind_solver.ui.widgets.stat_options import StatOptions, BASIC, ADVANCED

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
        self.modele_choice_cb.addItems(SOLVERS.keys())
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
        self.stats = StatOptions(basic_prefix="Show ", checked=BASIC)
        self.stats.add_to(self.layout_results_gb, BASIC)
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
        self.stats.add_to(self.adv_layout_results_gb, ADVANCED)
        #=====Progress Bar=====#
        self.progress_bar = QProgressBar(minimum=0, maximum=100, value=0, textVisible=True)
        self.main_layout.addWidget(self.progress_bar)
        #=====Simulation Btn=====#
        self.run_simulation_btn = QPushButton("Run Simulation")
        self.run_simulation_btn.clicked.connect(self.run_simulation)
        self.main_layout.addWidget(self.run_simulation_btn)

    def run_simulation(self) :
        self.parent.sidebar.enabled(False)
        #=====Disable simulation=====#
        self.run_simulation_btn.setEnabled(False)
        self.modele_choice_cb.setEnabled(False)
        self.nb_simulations_sb.setEnabled(False)
        self.stats.set_enabled(False)

        self.nb_simulations = self.nb_simulations_sb.value()
        solver_name = self.modele_choice_cb.currentText()
        self.worker = Simulator([(solver_name, SOLVERS[solver_name].run)], self.nb_simulations, self.settings)
        self.thread = start_worker(self, self.worker)
        
        self.worker.progress.connect(self.update_percentage)
        self.worker.failed.connect(self.failed_simulator)
        self.worker.finished.connect(self.display_results)

        self.thread.start()

    def failed_simulator(self, error):
        QMessageBox.critical(self, "Error", f"Error while simulating : {error}")

    def display_results(self, simulator_results) :
        display = self.stats.values()
        solver_name = next(iter(simulator_results))
        results = simulator_results[solver_name]

        save_entry("simulation", {"solver": solver_name, "results": results,
                                  "nb": self.nb_simulations, "display": display,
                                  "settings": dict(self.settings)})
        self.results_display = SimulationResultsWindow(self.parent, display, results, self.nb_simulations, solver_name, self.settings)
        self.results_display.exec()
        self.parent.sidebar.enabled(True)
        #=====Enable Simulation=====#
        self.run_simulation_btn.setEnabled(True)
        self.modele_choice_cb.setEnabled(True)
        self.nb_simulations_sb.setEnabled(True)
        self.stats.set_enabled(True)
        #=====Reset the progress bars=====#
        self.progress_bar.setValue(0)

    def update_percentage(self, _, percentage) :
        self.progress_bar.setValue(percentage)