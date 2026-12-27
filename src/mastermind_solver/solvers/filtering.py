from mastermind_solver.core.rules import create_combination, create_S, feedback, sort

def play_by_filtering(first_guess, choose):
    def play(length, nb_colors, repetitions, rng):
        secret = create_combination(length, nb_colors, repetitions, rng)
        S_complet = create_S(length, nb_colors, repetitions)
        S_possible = S_complet
        guess = first_guess(length, nb_colors)
        response = feedback(secret, guess)
        tries = 1
        while response != (length, 0):
            S_possible = sort(S_possible, guess, response)
            guess = choose(S_complet, S_possible)
            response = feedback(secret, guess)
            tries+=1
        return tries
    return play