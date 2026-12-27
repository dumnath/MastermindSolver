from PySide6.QtWidgets import (QColorDialog, QWidget, QVBoxLayout, 
                               QLabel, QPushButton, QGroupBox, QComboBox, QSpinBox, 
                               QCheckBox, QFormLayout, QScrollArea, QSlider)
from PySide6.QtGui import QFontDatabase, QFont
from PySide6.QtCore import Qt
from mastermind_solver.core.difficulties import DIFFICULTIES

FONT_SIZE = [10, 12, 14]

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