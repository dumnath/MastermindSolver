from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                               QLabel, QPushButton, QGridLayout, 
                               QMessageBox)
from PySide6.QtGui import QIcon
from PySide6.QtCore import QSize, Qt
from mastermind_solver.workers import start_worker, HintWorker
from mastermind_solver.core.colors import COLORS
from mastermind_solver.core.game import MastermindGame
from mastermind_solver.core.history_store import save_entry
from mastermind_solver.ui.widgets.pegs import create_palette_button, fill_board, set_color, unfade, fade
from mastermind_solver.ui.style import refresh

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
        #=====Attempts & Feedback Labels=====#
        self.pegs, self.feedback_pegs = fill_board(self.board_layout, self.settings["max_attempts"], self.settings["length"])
        #========== PALETTE LAYOUT ==========#
        #====================================#
        self.palette_layout = QHBoxLayout()
        self.main_layout.addLayout(self.palette_layout)
        self.palette_layout.addStretch()
        #==Buttons==#
        self.colors = [COLORS[i] for i in range(self.settings["nb_colors"])]
        self.color_btns = []
        for color in self.colors :
            btn = create_palette_button(color)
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
            set_color(peg, color)
            unfade(peg)

    def cancel_button_clicked(self) :
        if self.game.remove_color() :
            column = len(self.game.current_guess)
            peg = self.pegs[(self.current_row, column)]
            fade(peg)
            refresh(peg)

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
            set_color(label, "black")
        for i in range(wrong_placed) :
            label = self.feedback_pegs[(self.current_row, i+well_placed)]
            set_color(label, "white")

    def end_game(self, won) :
        save_entry("game", {"secret": self.game.secret_combination_colors,
                    "guesses": self.guesses, "won": won, "used_hints" : self.used_hints, "settings" : dict(self.settings)})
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
                f"You lost!\nThe code was: {' '.join(self.game.secret_combination_colors)}"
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
            set_color(peg, "")
            unfade(peg)
        for peg in self.feedback_pegs.values() :
            set_color(peg, "")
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
            set_color(label, best_guess[i])
            fade(label)
        if hints_left <= 0:
            self.hint_btn.setText("Hint")
            self.hint_btn.setEnabled(False)
        else :
            self.hint_btn.setText(f"Hint ({hints_left})")

    def hint_failed(self, error):
        QMessageBox.critical(self, "Error", f"Could not provide any hint: {error}")

    def set_waiting(self, waiting):
        self.parent.sidebar.enabled(not waiting)
        for button in [self.check_btn, self.cancel_btn, self.new_btn,
                   self.hint_btn, *self.color_btns]:
            button.setEnabled(not waiting)