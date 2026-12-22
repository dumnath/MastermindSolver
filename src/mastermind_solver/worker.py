from PySide6.QtCore import QObject, Signal, QThread
from mastermind_solver.solvers.functions import create_random_combination, check_given_answer, sort, create_S, EQUIVALENCES, REVERSE_EQUIVALENCES
from mastermind_solver.solvers.entropy_solver import best_entropy_guess, entropy
from .statistics import average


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


class MastermindGame(QObject) :
    def __init__(self, settings) :
        super().__init__()
        self.settings = settings
        self.code_length = self.settings["length"]
        self.max_attempts = self.settings["max_attempts"]
        self.nb_colors = self.settings["nb_colors"]
        self.repetitions = self.settings["repetitions"]
        self.max_hints = self.settings["max_hints"]

        self.hints_left = self.max_hints
        self.previous_guesses = []

        self.secret_combination = create_random_combination(self.code_length, self.nb_colors, self.repetitions)
        self.current_guess = []

    def add_color(self, color) :
        if len(self.current_guess) < self.code_length :
            self.current_guess.append(color)
            return True
        return False

    def remove_color(self) :
        if len(self.current_guess) > 0 :
            self.current_guess.pop()
            return True
        return False

    def check(self) :
        if len(self.current_guess) != self.code_length:
            return None
        results = check_given_answer(self.current_guess, self.secret_combination)
        self.previous_guesses.append((self.current_guess.copy(), results))
        return results, results[0] == self.code_length

    def hint(self) :
        self.hints_left -= 1
        S_complete = create_S(self.code_length, self.nb_colors, self.repetitions)
        if len(self.previous_guesses) == 0 :
            best_guess = [REVERSE_EQUIVALENCES[number] for number in tuple((i % self.nb_colors) + 1 for i in range(self.code_length))]
            return best_guess, self.hints_left
        if self.repetitions :
            S_possible = S_complete
        else :
            S_possible = [code for code in S_complete if len(set(code)) == len(code)]
        for guess, results in self.previous_guesses :
            guess_tuple = tuple(EQUIVALENCES[color] for color in guess)
            S_possible = sort(S_possible, guess_tuple, results)
        best_guess_tuple = best_entropy_guess(S_complete, S_possible)
        if not best_guess_tuple :
            raise ValueError("Problem while calculating the hint : S_possible is empty")
        best_guess = [REVERSE_EQUIVALENCES[number] for number in best_guess_tuple]
        return best_guess, self.hints_left

class GameAnalyzer(QObject) :
    progress = Signal(int)
    finished = Signal(list, list, list, list, float)
    def __init__(self, settings, guesses):
        super().__init__()

        self.code_length = settings["length"]
        self.nb_colors = settings["nb_colors"]
        self.max_attempts = settings["max_attempts"]
        self.repetitions = settings["repetitions"]
        self.guesses = guesses
        self.len_s = []
        self.guesses_analyzed = []

    def run(self) :
        S_complet = create_S(self.code_length, self.nb_colors, self.repetitions)
        self.len_s.append(len(S_complet))
        S_possible = S_complet
        for i in range(len(self.guesses)):
            guess_data = self.guesses[i]
            guess = tuple(EQUIVALENCES[color] for color in guess_data["colors"])
            feedback = (guess_data["well_placed"], guess_data["wrong_placed"])
            entropy_guess = entropy(S_possible, guess)
            best_guess = best_entropy_guess(S_complet, S_possible)
            best_guess_color = [REVERSE_EQUIVALENCES[number] for number in best_guess]
            best_guess_entropy = entropy(S_possible, best_guess)
            guess_analysis = {"colors" : guess_data["colors"], 
                              "feedback" : feedback, 
                              "entropy" : round(entropy_guess, 4), 
                              "best_guess" : best_guess_color,
                              "best_guess_entropy" : round(best_guess_entropy, 4)}
            self.guesses_analyzed.append(guess_analysis)
            S_possible = sort(S_possible, guess, feedback)
            self.len_s.append(len(S_possible))
            self.progress.emit(int((i+1)/len(self.guesses)*100))

        entropies = [g["entropy"] for g in self.guesses_analyzed]
        best_entropies = [g["best_guess_entropy"] for g in self.guesses_analyzed]
        average_entropy = average(entropies)
        self.finished.emit(self.guesses_analyzed, self.len_s, entropies, best_entropies, average_entropy)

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