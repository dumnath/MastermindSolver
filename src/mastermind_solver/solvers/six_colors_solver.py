from ..core.rules import create_combination, feedback

def play(length, nb_colors, repetitions, rng, exclude=False):
    secret = create_combination(length, nb_colors, repetitions, rng)
    tries = 0
    colors = []
    for color in range(1, nb_colors+1):
        tries+=1
        well_placed, _ = feedback(secret, (color, ) *length)
        if well_placed == length:
            return tries
        colors += [color]*well_placed
        if len(colors) == length:
            break

    tried = set()
    while True:
        rng.shuffle(colors)
        guess = tuple(colors)
        if exclude:
            if guess in tried:
                continue
            tried.add(guess)
        tries+=1
        if guess==secret:
            return tries