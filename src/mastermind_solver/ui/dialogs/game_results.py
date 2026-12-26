from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, 
                               QScrollArea, QDialog, QGridLayout)
from PySide6.QtGui import Qt
from mastermind_solver.ui.widgets.pegs import fill_board, set_color, create_peg
from mastermind_solver.ui.dialogs.analysis_dialog import AnalyzeWindow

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
            secret_layout.addWidget(create_peg(self.secret[i]))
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
        pegs, feedback_pegs = fill_board(board_layout, self.settings["max_attempts"], self.settings["length"])
        for i, guess in enumerate(self.guesses):
            [set_color(pegs[i, j], c) for j, c in enumerate(guess["colors"])]
            feedback_list = ["black"] * guess["well_placed"] + ["white"] * guess["wrong_placed"]
            [set_color(feedback_pegs[(i, j)], c) for j, c in enumerate(feedback_list)]

        board_layout.setHorizontalSpacing(5)
        board_layout.setVerticalSpacing(5)
        return board_layout

    def analyze(self):
        analyze_window = AnalyzeWindow(self.parent, self.settings, self.guesses, self.won)
        analyze_window.exec()