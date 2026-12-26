from PySide6.QtWidgets import QCheckBox

BASIC = ("total_time", "average_time", "average_guesses", "min_guesses", "max_guesses")
ADVANCED = ("median", "quartiles", "iqr", "std_dev", "variance", "graph")

LABELS = {
    "total_time": "Total Time", "average_time": "Average Time",
    "average_guesses": "Average Guesses", "min_guesses": "Minimum Guesses",
    "max_guesses": "Maximum Guesses", "median": "Median", "quartiles": "Quartiles",
    "iqr": "Interquartile Range", "std_dev": "Standard Deviation",
    "variance": "Variance", "graph": "Modele Distribution Graph",
}

class StatOptions:
    def __init__(self, basic_prefix="", checked=BASIC+ADVANCED):
        self.boxes = {}
        for key, label in LABELS.items():
            text = basic_prefix + label if key in BASIC else label
            box = QCheckBox(text)
            box.setChecked(key in checked)
            self.boxes[key] = box

    def add_to(self, layout, keys):
        for key in keys:
            layout.addWidget(self.boxes[key])

    def values(self):
        return {key: box.isChecked() for key, box in self.boxes.items()}

    def set_enabled(self, enabled):
        for box in self.boxes.values():
            box.setEnabled(enabled)