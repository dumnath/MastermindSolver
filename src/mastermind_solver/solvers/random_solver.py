from ..core.rules import create_combination

def play(length, nb_colors, repetitions, rng, exclude=False):
    secret = create_combination(length, nb_colors, repetitions, rng)
    tried = set()
    tries = 0
    while True :
        guess = create_combination(length, nb_colors, repetitions, rng)
        if exclude:
            if guess in tried:
                continue
            tried.add(guess)
        tries+=1
        if guess==secret:
            return tries