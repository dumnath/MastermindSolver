from .functions import create_random_combination, check_given_answer, color_list
import time
import random as rd

EXCLUDING_SIX_COLORS_SOLVER_DESCRIPTION = """The Excluding Six Colors Solver is an algorithm that uses the same strategy as the Six Colors Solver to solve the Mastermind game.
However, it also keeps track of the previously tried combinations and excludes them from future attempts. This makes it more efficient than the Six Colors Solver and also the fastest of all the solvers."""

def launch_game(comb_length, nb_colors, repetitions, rng):
    colors = [color_list[i] for i in range(nb_colors)]
    tries = 0
    combination = create_random_combination(comb_length, nb_colors, repetitions, rng)
    combination_colors = []
    tried_combinations = []
    for i in colors :
        given_answer = [i for j in range(comb_length)]
        correct_color_and_pos, _ = check_given_answer(given_answer, combination)
        tries +=1
        if correct_color_and_pos == comb_length:
            return tries
        if correct_color_and_pos > 0 :
            for j in range(correct_color_and_pos) :
                combination_colors.append(i)
        if len(combination_colors) == comb_length:
            break
    while correct_color_and_pos != comb_length :
        rd.shuffle(combination_colors) 
        given_answer = combination_colors.copy()
        if given_answer in tried_combinations :
            continue
        correct_color_and_pos, _ = check_given_answer(given_answer, combination)
        tries +=1
        tried_combinations.append(given_answer.copy())
    return tries


def launch_excluding_six_colors_solver(nb_simulations, settings, progress_callback=None) :
    comb_length = settings["length"]
    nb_colors = settings["nb_colors"]
    repetitions = settings["repetitions"]
    if settings["seed_bool"] :
        rng = rd.Random(settings["seed"])
    else :
        rng = rd.Random()
    tries_list = []
    average_tries = 0
    start = time.time()
    for i in range(nb_simulations) :
        tries = launch_game(comb_length, nb_colors, repetitions, rng)
        tries_list.append(tries)
        average_tries += tries
        if progress_callback :
            progress = int((i+1)/nb_simulations*100)
            progress_callback("Excluding Six Colors Solver", progress)
        else :
            print(f"Simulation {i+1} / {nb_simulations} finished")
           
    end = time.time()
    delta_time = end - start
    average_delta_time = delta_time / nb_simulations
    average_tries /= nb_simulations

    return delta_time, average_delta_time, average_tries, min(tries_list), max(tries_list), tries_list


if __name__ == "__main__" :
    try :
        nb_simulations = int(input("Number of simulations : "))
    except ValueError :
        print("Incorrect Number")
        exit()

    delta_time, average_delta_time, average_tries, min_tries, max_tries, _ = launch_excluding_six_colors_solver(nb_simulations, {"length": 4, "nb_colors": 6, "repetitions": True, "seed_bool": False, "seed": None})
    print(f"Results of {nb_simulations} simulations using the Random Solver")
    print(f"Total time spent : {delta_time}")
    print(f"Time spent on 1 simulation on average : {average_delta_time}")
    print(f"Average number of tries : {average_tries}")
    print(f"Least number of tries : {min_tries}")
    print(f"Greatest number of tries : {max_tries}")