from PySide6.QtWidgets import QApplication
from mastermind_solver.ui.main_window import MainWindow
import mastermind_solver.resources_rc
from mastermind_solver.config import check_config
import sys

def main() :
    check_config()
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__" :
    main()