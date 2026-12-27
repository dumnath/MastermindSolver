from PySide6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QGroupBox, 
                                QScrollArea, QTabWidget, QToolButton)
from PySide6.QtCore import Qt
from mastermind_solver.solvers import SOLVERS
from mastermind_solver.ui.texts import TEXTS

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
        
        for solver_name, solver in SOLVERS.items() :
            title, label = self.create_description(solver_name, solver.description)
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