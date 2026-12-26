from .colors import EQUIVALENCES, REVERSE_EQUIVALENCES
from .rules import create_combination, feedback, create_S, sort, first_guess_cycle
from .entropy import best_entropy_guess

class MastermindGame:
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

        self.secret_combination = create_combination(self.code_length, self.nb_colors, self.repetitions)
        self.secret_combination_colors = [REVERSE_EQUIVALENCES[number] for number in self.secret_combination]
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
        results = feedback(self.current_guess, self.secret_combination_colors)
        self.previous_guesses.append((self.current_guess.copy(), results))
        return results, results[0] == self.code_length

    def hint(self) :
        self.hints_left -= 1
        S_complete = create_S(self.code_length, self.nb_colors, self.repetitions)
        S_possible = S_complete
        if len(self.previous_guesses) == 0 :
            best_guess = [REVERSE_EQUIVALENCES[number] for number in first_guess_cycle(self.code_length, self.nb_colors)]
            return best_guess, self.hints_left
        for guess, results in self.previous_guesses :
            guess_tuple = tuple(EQUIVALENCES[color] for color in guess)
            S_possible = sort(S_possible, guess_tuple, results)
        best_guess_tuple = best_entropy_guess(S_complete, S_possible)
        if not best_guess_tuple :
            raise ValueError("Problem while calculating the hint : S_possible is empty")
        best_guess = [REVERSE_EQUIVALENCES[number] for number in best_guess_tuple]
        return best_guess, self.hints_left
