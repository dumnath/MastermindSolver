import random as rd
from itertools import product
color_list = ['red', 'blue', 'green', 'yellow', 'black', 'orange', 'brown', 'purple']
color_shortcuts = {'r': 'red', 'b': 'blue', 'g': 'green', 'y': 'yellow', 'bk': 'black', 'w': 'white', 'b' : 'brown', 'p' : 'purple'}
EQUIVALENCES = {"red" : 1, "blue" : 2, "green" : 3, "yellow" : 4, "black" : 5, "orange" : 6, "brown" : 7, "purple" : 8}
REVERSE_EQUIVALENCES = {1 : "red", 2 : "blue", 3 : "green", 4 : "yellow", 5 : "black", 6 : "orange", 7 : "brown", 8 : "purple"}

def sort(S, guess, response):
    new_S = []

    for code in S :
        if check_answer_adv_algo(code, guess) == response :
            new_S.append(code)
    return new_S

def create_random_combination(comb_size, nb_colors, repetitions=True, rng=None) :
    if rng == None :
        rng=rd
    colors = [color_list[i] for i in range(nb_colors)]
    if repetitions :
        return [rng.choice(colors) for i in range(comb_size)]
    else :
        comb = []
        for i in range(comb_size) :
            choice = rng.choice(colors)
            colors.remove(choice)
            comb.append(choice)
        return comb

def check_given_answer(given_answer, combination):
    correct_color_and_pos = 0
    correct_color_wrong_pos = 0

    answer_copy = given_answer.copy()
    combination_copy = combination.copy()

    for i in range(len(combination)):
        if answer_copy[i] == combination_copy[i]:
            correct_color_and_pos +=1
            answer_copy[i] = None
            combination_copy[i] = None
    for i in range(len(combination)) :
        if answer_copy[i] is not None and answer_copy[i] in combination_copy:
            correct_color_wrong_pos +=1
            j = combination_copy.index(answer_copy[i])
            combination_copy[j] = None

    return correct_color_and_pos, correct_color_wrong_pos



def create_combination(length, nb_colors, repetitions, rng) :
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

def check_answer_adv_algo(solution, given_answer) :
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
