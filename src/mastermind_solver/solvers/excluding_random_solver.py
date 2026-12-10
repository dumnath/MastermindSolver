from .functions import create_random_combination, check_given_answer
import time
import random as rd

EXCLUDING_RANDOM_SOLVER_DESCRIPTION = """The Excluding Random Solver is a simple algorithm that generates random combinations until it finds the correct one, like the Random Solver.
However, it keeps track of the combinations it has already tried and excludes them from future attempts. This makes it more efficient than the Random Solver, as it avoids repeating the same combinations."""

def launch_game(comb_length, nb_colors, repetitions, rng):
    tries = 1
    combination = create_random_combination(comb_length, nb_colors, repetitions, rng)
    tried_combination = []
    given_answer = create_random_combination(comb_length, nb_colors, repetitions)
    correct_color_and_pos, _ = check_given_answer(given_answer, combination)
    while correct_color_and_pos != comb_length:
        tried_combination.append(given_answer)
        given_answer = create_random_combination(comb_length, nb_colors, repetitions)
        if given_answer in tried_combination :
            continue
        correct_color_and_pos, _ = check_given_answer(given_answer, combination)
        tries +=1
    return tries

def launch_excluding_random_solver(nb_simulations, settings, progress_callback=None) :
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
            progress_callback("Excluding Random Solver", progress)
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
        print("Incorrect number")
        exit()
    delta_time, average_delta_time, average_tries, min_tries, max_tries, _  = launch_excluding_random_solver(nb_simulations, {"length": 4, "nb_colors": 6, "repetitions": True, "seed_bool": False, "seed": None})
    print(f"Results of {nb_simulations} simulations using the Excluding Random Solver")
    print(f"Total time spent : {delta_time}")
    print(f"Time spent on 1 simulation on average : {average_delta_time}")
    print(f"Average number of tries : {average_tries}")
    print(f"Least number of tries : {min_tries}")
    print(f"Greatest number of tries : {max_tries}")