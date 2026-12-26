from PySide6.QtWidgets import QGraphicsOpacityEffect, QHBoxLayout, QLabel, QPushButton, QWidget
from mastermind_solver.ui.style import set_property

def create_peg(color="", role="peg"):
    label = QLabel()
    label.setProperty("role", role)
    if color:
        label.setProperty("color", color)
    return label

def set_color(widget, color):
    set_property(widget, "color", color)

def fade(widget, opacity=0.5):
    effect = QGraphicsOpacityEffect(widget)
    effect.setOpacity(opacity)
    widget.setGraphicsEffect(effect)

def unfade(widget):
    widget.setGraphicsEffect(None)

def create_palette_button(color, size=25):
    button = QPushButton()
    button.setFixedSize(size, size)
    button.setProperty("role", "palette")
    button.setProperty("color", color)
    return button

def create_peg_row(colors):
    widget = QWidget()
    layout = QHBoxLayout(widget)

    for color in colors :
        layout.addWidget(create_peg(color))

    return widget

def fill_board(layout, rows, length):
    pegs, feedback_pegs = {}, {}
    for i in range(rows):
        for j in range(length):
            peg = create_peg()
            pegs[(i, j)] = peg
            layout.addWidget(peg, i, j)
            layout.setColumnMinimumWidth(j, 70)
    for i in range(rows):
        for j in range(length):
            feedback = create_peg(role="feedback")
            feedback_pegs[(i, j)] = feedback
            layout.addWidget(feedback, i, j + length)
            layout.setColumnMinimumWidth(j + length, 10)
    return pegs, feedback_pegs