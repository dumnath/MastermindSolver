from .colors import EQUIVALENCES, REVERSE_EQUIVALENCES
from .entropy import best_entropy_guess, entropy
from .rules import create_S, sort
from core.stats import average

def analyze_game(settings, guesses, progress_callback=None) :
        S_complet = create_S(settings["length"], settings["nb_colors"], settings["repetitions"])
        len_s = [len(S_complet)]
        analyzed_guesses = []
        S_possible = S_complet
        for i, guess_data in enumerate(guesses):
            guess = tuple(EQUIVALENCES[color] for color in guess_data["colors"])
            feedback = (guess_data["well_placed"], guess_data["wrong_placed"])
            best_guess = best_entropy_guess(S_complet, S_possible)
            guess_analysis = {"colors" : guess_data["colors"], 
                              "feedback" : feedback, 
                              "entropy" : round(entropy(S_possible, guess), 4), 
                              "best_guess" : [REVERSE_EQUIVALENCES[number] for number in best_guess],
                              "best_guess_entropy" : round(entropy(S_possible, best_guess), 4)}
            analyzed_guesses.append(guess_analysis)
            S_possible = sort(S_possible, guess, feedback)
            len_s.append(len(S_possible))
            if progress_callback:
                progress_callback(int((i+1)*100//len(guesses)))

        entropies = [g["entropy"] for g in analyzed_guesses]
        best_entropies = [g["best_guess_entropy"] for g in analyzed_guesses]
        return analyzed_guesses, len_s, entropies, best_entropies, average(entropies)

def guess_quality(entropy, best_guess_entropy, won):
    if won and entropy == 0:
        return 100.00
    
    if best_guess_entropy <= 0:
        return 0.0

    quality = (
        entropy / best_guess_entropy
    ) * 100

    return round(max(0.0, min(quality, 100.0)), 2)
