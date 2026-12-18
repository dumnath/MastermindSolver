from PySide6.QtCore import QObject, Signal
from mastermind_solver.solvers.functions import create_random_combination, check_given_answer, sort, create_S, EQUIVALENCES, REVERSE_EQUIVALENCES
from mastermind_solver.solvers.entropy_solver import best_entropy_guess

class Simulator(QObject):
    progress = Signal(str, int)
    finished = Signal(str, object)
    def __init__(self, solver_name, solver, nb_simulations, settings):
        super().__init__()
        self.solver_name = solver_name
        self.solver = solver
        self.nb_simulations = nb_simulations
        self.settings = settings

    def run(self):
        results = self.solver(self.nb_simulations, self.settings, self.progress.emit)
        self.finished.emit(self.solver_name, results)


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

class HistoryLoader(QObject):
    def __init__(self):
        super().__init__()
