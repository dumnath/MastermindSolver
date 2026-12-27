from PySide6.QtCore import QObject, Signal, QThread
from mastermind_solver.core.analysis import analyze_game

def start_worker(owner, worker):
    thread = QThread(owner)
    worker.moveToThread(thread)
    thread.started.connect(worker.run)
    worker.finished.connect(thread.quit)
    worker.failed.connect(thread.quit)
    thread.finished.connect(worker.deleteLater)
    thread.finished.connect(thread.deleteLater)
    return thread

class Simulator(QObject):
    failed = Signal(str)
    progress = Signal(str, int)
    finished = Signal(object)
    def __init__(self, solvers, nb_simulations, settings):
        super().__init__()
        self.solvers = solvers
        self.nb_simulations = nb_simulations
        self.settings = settings

    def run(self):
        results = {}
        try:
            for name, solver in self.solvers :
                results[name] = solver(self.nb_simulations, self.settings, self.progress.emit)
        except Exception as error:
            self.failed.emit(str(error))
            return
        self.finished.emit(results)

class GameAnalyzer(QObject) :
    progress = Signal(int)
    finished = Signal(list, list, list, list, float)
    failed = Signal(str)

    def __init__(self, settings, guesses):
        super().__init__()
        self.settings = settings
        self.guesses = guesses

    def run(self) :
        try :
            result = analyze_game(self.settings, self.guesses, self.progress.emit)
        except Exception as error:
            self.failed.emit(str(error))
            return
        self.finished.emit(result[0], result[1], result[2], result[3], result[4])

class HintWorker(QObject):
    finished = Signal(list, int)
    failed = Signal(str)

    def __init__(self, game):
        super().__init__()
        self.game = game

    def run(self):
        try:
            guess, left = self.game.hint()
        except Exception as error:
            self.failed.emit(str(error))
        else:
            self.finished.emit(guess, left)