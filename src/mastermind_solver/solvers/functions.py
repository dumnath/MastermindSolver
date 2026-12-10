import random as rd
color_list = ['red', 'blue', 'green', 'yellow', 'black', 'orange', 'brown', 'purple']
color_shortcuts = {'r': 'red', 'b': 'blue', 'g': 'green', 'y': 'yellow', 'bk': 'black', 'w': 'white', 'b' : 'brown', 'p' : 'purple'}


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
