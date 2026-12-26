import random as rd
from itertools import product

def sort(S, guess, response):
    return [code for code in S if feedback(code, guess)==response]

def create_combination(length, nb_colors, repetitions=True, rng=None) :
    if rng == None :
        rng = rd
    if repetitions:
        return tuple(
            rng.randint(1, nb_colors)
            for _ in range(length)
        )
    return tuple(rng.sample(range(1, nb_colors + 1), length))

def create_S(comb_length, nb_colors, repetitions) :
    S = list(product(range(1,nb_colors+1), repeat=comb_length))
    if not repetitions :
        S = [code for code in S if len(set(code)) == len(code)]
    return S

def feedback(solution, given_answer) :
    solution_copy = list(solution)
    answer_copy = list(given_answer)
    well_placed = 0
    wrong_placed = 0

    for i in range(len(solution_copy)) :
        if solution_copy[i] == answer_copy[i] :
            well_placed += 1
            solution_copy[i], answer_copy[i] = None, None
    for i in range(len(solution_copy)):
        if answer_copy[i] is not None and answer_copy[i] in solution_copy:
            wrong_placed += 1
            j = solution_copy.index(answer_copy[i])
            solution_copy[j] = None

    return well_placed, wrong_placed

def first_guess_pairs(length, nb_colors):
    return tuple(i // 2 + 1 for i in range(length))

def first_guess_cycle(length, nb_colors):
    return tuple(i % nb_colors + 1 for i in range(length))