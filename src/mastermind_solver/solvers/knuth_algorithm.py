from ..core.rules import feedback, first_guess_cycle
from .filtering import play_by_filtering

def minimax(S_complet, S_possible):
    if len(S_possible) == 0 :
        return None
    best_guess = None
    best_score = float("inf")
    for guess in S_complet :
        groups = {}

        for code in S_possible :
            response = feedback(code, guess)

            groups[response] = groups.get(response, 0) + 1

        worst_case = max(groups.values())

        if worst_case < best_score :
            best_guess = guess
            best_score = worst_case
        elif worst_case == best_score :
            if guess in S_possible and best_guess not in S_possible :
                best_guess = guess

    return best_guess

play = play_by_filtering(first_guess_cycle, minimax)