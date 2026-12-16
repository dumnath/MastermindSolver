from PySide6.QtWidgets import (QColorDialog, QFrame, QWidget, QHBoxLayout, QVBoxLayout, 
                               QLabel, QPushButton, QGroupBox, QComboBox, QSpinBox, 
                               QCheckBox, QFormLayout, QProgressBar, QScrollArea, QGridLayout, 
                               QMessageBox, QGraphicsOpacityEffect, QSlider, QTabWidget, QToolButton)
from PySide6.QtGui import Qt, QIcon, QFontDatabase, QFont
from PySide6.QtCore import QThread, QSize

class SideBar(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setProperty("sidebar", True)
        self.parent = parent

        self.expanded = True
        self.expanded_width = 200
        self.collapsed_width = 64

        self.setFixedWidth(self.expanded_width)

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(8, 8, 8, 8)
        self.main_layout.setSpacing(8)

        self.buttons = {}
        self.add_button("Home", "home.svg")
        self.add_button("Play", "play.svg")
        self.add_button("Simulate", "simulate.svg")
        self.add_button("Compare", "compare.svg")
        self.add_button("History", "history.svg")
        self.add_button("Settings", "settings.svg")
        self.add_button("Information", "info.svg")

        self.main_layout.addStretch()

        self.collapse_btn = QPushButton("Collapse")
        self.collapse_btn.setIcon(QIcon(":/Icons/collapse.svg"))
        self.collapse_btn.setIconSize(QSize(16, 16))
        self.collapse_btn.clicked.connect(self.toggle_sidebar)
        self.main_layout.addWidget(self.collapse_btn)


    def add_button(self, name, icon_path):
        button = QPushButton(name)
        button.setIcon(QIcon(f":/Icons/{icon_path}"))
        button.setIconSize(QSize(24, 24))
        button.setCheckable(True)
        button.clicked.connect(lambda: self.on_button_clicked(name))
        self.main_layout.addWidget(button)
        self.buttons[name] = button

    def on_button_clicked(self, name):
        if name == "Home":
            self.parent.show_home()
        elif name == "Play":
            self.parent.show_play()
        elif name == "Simulate":
            self.parent.show_simulation()
        elif name == "Compare":
            self.parent.show_comparison()
        elif name == "History":
            self.parent.show_history()
        elif name == "Settings":
            self.parent.show_settings()
        elif name == "Information":
            self.parent.show_info()

    def toggle_sidebar(self):
        if self.expanded:
            self.setFixedWidth(self.collapsed_width)
            for button in self.buttons.values():
                button.setText("")

            self.collapse_btn.setText("")
            self.collapse_btn.setIcon(QIcon(":/Icons/expand.svg"))
        else:
            self.setFixedWidth(self.expanded_width)
            for name, button in self.buttons.items():
                button.setText(name)

            self.collapse_btn.setText("Collapse")
            self.collapse_btn.setIcon(QIcon(":/Icons/collapse.svg"))

        self.expanded = not self.expanded

    def enabled(self, enabled_status) :
        for button in self.buttons.values() :
            button.setEnabled(enabled_status)