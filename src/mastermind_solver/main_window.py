from PySide6.QtWidgets import QMainWindow, QApplication, QWidget, QHBoxLayout, QStackedWidget
from PySide6.QtGui import QIcon, QFont, QColor
from PySide6.QtCore import QFile, QTextStream
from mastermind_solver.sidebar import SideBar
from mastermind_solver.frames import HomePageFrame, SimulationFrame, ComparisonFrame, PlayFrame, SettingsFrame, InformationFrame, HistoryFrame
from mastermind_solver.config import config_path
import tomlkit as tlk

class MainWindow(QMainWindow) :
    def __init__(self) :
        super().__init__()

        self.setWindowTitle("Mastermind Simulator")
        self.setWindowIcon(QIcon(":/Icons/logo.ico"))
        self.setGeometry(275, 50, 800, 600)

        self.load_settings()

        self.apply_font()
        self.apply_style()
        self.main_widget = QWidget()
        self.main_layout = QHBoxLayout(self.main_widget)
        self.sidebar = SideBar(self)
        self.main_layout.addWidget(self.sidebar)

        self.current_frame = None
        self.setCentralWidget(self.main_widget)
        self.show_home()

    def show_frame(self, new_frame) :
        if self.current_frame is not None :
            self.main_layout.removeWidget(self.current_frame)
            self.current_frame.hide()
            self.current_frame.deleteLater()
        self.current_frame = new_frame
        self.main_layout.addWidget(new_frame)


    def show_home(self) :
        self.show_frame(HomePageFrame(self, self.game_settings))
    def show_simulation(self) :
        self.show_frame(SimulationFrame(self, self.simulation_settings))
    def show_comparison(self):
        self.show_frame(ComparisonFrame(self, self.simulation_settings))
    def show_play(self):
        self.show_frame(PlayFrame(self, self.game_settings))
    def show_history(self):
        self.show_frame(HistoryFrame(self))
    def show_settings(self):
        self.show_frame(SettingsFrame(self, self.game_settings, self.simulation_settings, self.app_settings))
    def show_info(self):
        self.show_frame(InformationFrame(self))

    def apply_font(self) :
        font = QFont(self.app_settings["font-family"], self.app_settings["font-size"])
        QApplication.instance().setFont(font)
        self.apply_style()

    def apply_style(self) :
        primary_color = self.app_settings["primary-color"]

        resource_path = f":/Themes/{self.app_settings['style']}.qss"
        file = QFile(resource_path)
        if file.open(QFile.ReadOnly | QFile.Text) :
            stream = QTextStream(file)
            stylesheet = stream.readAll()
            file.close()
        else :
            print(f"Failed to open resource file: {resource_path}")
            return

        color_palette = self.generate_color_palette(primary_color)
        for key, color in color_palette.items() :
            stylesheet = stylesheet.replace(key.upper(), color)
        QApplication.instance().setStyleSheet(stylesheet)

    def generate_color_palette(self, primary_color) :
        color = QColor(primary_color)
        h, s, v, _=color.getHsv()
        return {
            "primary" : primary_color,
            "hover" : self.create_color(h, s, int(v*0.75)),
            "pressed" : self.create_color(h, s, min(255, int(v*1.2))),
            "disabled" : self.create_color(h, int(s*0.4), int(v*0.65)) }

    def create_color(self, h, s, v) :
        c = QColor()
        c.setHsv(h, s, v)
        return c.name()
    
    def plot_color(self) :
        if self.app_settings["style"] == "light" :
            return "w"
        else :
            return "#2a2a2a"

    def load_settings(self) :
        with open(config_path, mode = "rt", encoding="utf-8") as file :
            global_settings = tlk.load(file)
            self.game_settings = global_settings["game"]
            self.simulation_settings = global_settings["simulation"]
            self.app_settings = global_settings["app"]

    def save_settings(self) : 
        global_settings = {"game" : self.game_settings, "simulation" : self.simulation_settings, "app" : self.app_settings}
        with open(config_path, mode="wt", encoding="utf-8") as file :
            tlk.dump(global_settings, file)