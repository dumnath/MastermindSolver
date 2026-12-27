from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QGroupBox, QFrame
from PySide6.QtCore import Qt
from mastermind_solver.core.colors import COLORS
from mastermind_solver.ui.widgets.pegs import create_palette_button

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
        for color in COLORS[:game_settings["nb_colors"]] :
            btn = create_palette_button(color)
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