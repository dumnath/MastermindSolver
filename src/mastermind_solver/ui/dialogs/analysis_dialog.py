from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, 
                               QScrollArea, QDialog, QMessageBox, 
                               QGroupBox, QFormLayout, QProgressBar)
from PySide6.QtGui import Qt
from mastermind_solver.workers import GameAnalyzer, start_worker
import pyqtgraph as pg
from mastermind_solver.core.analysis import guess_quality
from mastermind_solver.ui.widgets.pegs import create_peg_row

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

        self.worker = GameAnalyzer(self.settings, self.guesses)
        self.thread = start_worker(self, self.worker)

        self.worker.progress.connect(self.update_percentage)
        self.worker.finished.connect(self.display_results)
        self.worker.failed.connect(self.analysis_failed)

        self.thread.start()

    def analysis_failed(self, error):
        QMessageBox.critical(self, "Error", f"An error occurred during the analysis:\n{error}")
        self.close_btn.setEnabled(True)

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
            quality = guess_quality(entropy, best_guess_entropy, i == len(guesses_analyzed) - 1 and self.won)

            gb_layout.addRow("Guess : ", create_peg_row(guess))
            gb_layout.addRow("Guess quality : ", QLabel(f"{quality}"))
            gb_layout.addRow("Guess entropy : ", QLabel(f"{entropy}"))
            gb_layout.addRow("Best guess : ", create_peg_row(best_guess))

            self.scroll_area_layout.addWidget(gb)

        self.display_graph(len_s, self.graph1, "blue", "Player guess", self.graphlegend1)
        self.display_graph(entropies, self.graph2, "blue", "Player guess", self.graphlegend2)
        self.display_graph(best_entropies, self.graph2, "yellow", "Best guess", self.graphlegend2)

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

    def reject(self):
        if self.close_btn.isEnabled():
            super().reject()