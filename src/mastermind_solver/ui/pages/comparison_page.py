from PySide6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QPushButton, QGroupBox, QSpinBox, 
                               QCheckBox, QFormLayout, QProgressBar, QScrollArea, QGridLayout, 
                               QMessageBox)
from PySide6.QtCore import Qt
from mastermind_solver.ui.dialogs import ComparisonResultsWindow
from mastermind_solver.workers import Simulator, start_worker
from mastermind_solver.core.history_store import save_entry
from mastermind_solver.solvers import SOLVERS
from mastermind_solver.ui.widgets.stat_options import StatOptions, BASIC, ADVANCED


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
        for solver_name in SOLVERS.keys() :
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
        self.stats = StatOptions()
        self.stats.add_to(self.scroll_layout, BASIC+ADVANCED)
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
        self.stats.set_enabled(False)
        self.run_comp_btn.setEnabled(False)
        self.nb_simulations = self.nb_simulations_sb.value()

        selected_solver = [(name, SOLVERS[name].run) for name, checkbox in self.solver_checkboxes.items() if checkbox.isChecked()]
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
        display = self.stats.values()
        save_entry("comparison", {"results": results, "nb": self.nb_simulations,
                          "display": display, "settings": dict(self.settings)})
        self.results_display = ComparisonResultsWindow(self.parent, display, results, self.nb_simulations, self.settings)
        self.results_display.exec()
        self.parent.sidebar.enabled(True)
        #=====Enable Comparison=====#
        self.nb_simulations_sb.setEnabled(True)
        for chb in self.solver_checkboxes.values() :
            chb.setEnabled(True)
        self.stats.set_enabled(True)
        self.run_comp_btn.setEnabled(True)
        self.main_layout.removeWidget(self.probar_scroll_area)
        self.probar_scroll_area.deleteLater()       