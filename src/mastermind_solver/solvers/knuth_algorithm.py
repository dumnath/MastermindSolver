import random as rd
from .functions import create_combination, create_S, check_answer_adv_algo
import time

KNUTH_ALGORITHM_SOLVER_DESCRIPTION = """The Knuth Algorithm Solver is a more complex algorithm that uses a minimax strategy to find the secret code.
It starts with an initial guess, and then uses the feedback from that guess to eliminate all impossible combinations from the set of possible combinations. To find the next guess, it evaluates all possible guesses and selects the one that minimizes the maximum number of remaining possibilities, based on the feedback it could recieve.
This approach is currently one of the most efficient algorithms, in terms of the number of tries needed to solve the Mastermind game (5 max), but it is also the slowest of all, due to the complexity of the calculations involved in determining the next guess."""

color_list = ['red', 'blue', 'green', 'yellow', 'black', 'orange', 'brown', 'purple']
EQUIVALENCES = {"red" : 1, "blue" : 2, "green" : 3, "yellow" : 4, "black" : 5, "orange" : 6, "brown" : 7, "purple" : 8}
REVERSE_EQUIVALENCES = {1 : "red", 2 : "blue", 3 : "green", 4 : "yellow", 5 : "black", 6 : "orange", 7 : "brown", 8 : "purple"}

def sort(S, guess, response):
    new_S = []

    for code in S :
        if check_answer_adv_algo(code, guess) == response :
            new_S.append(code)
    return new_S

def minimax(S_complet, S_possible):
    if len(S_possible) == 0 :
        return None
    best_guess = None
    best_score = float("inf")
    for guess in S_complet :
        groups = {}

        for code in S_possible :
            response = check_answer_adv_algo(code, guess)

            groups[response] = groups.get(response, 0) + 1

        worst_case = max(groups.values())

        if worst_case < best_score :
            best_guess = guess
            best_score = worst_case
        elif worst_case == best_score :
            if guess in S_possible and best_guess not in S_possible :
                best_guess = guess

    return best_guess


def launch_game(comb_length, nb_colors, repetitions, rng) :
    tries = 0
    solution = create_combination(comb_length, nb_colors, repetitions, rng)
    S_complet = create_S(comb_length, nb_colors, repetitions)
    S_possible = S_complet
    guess =  tuple((i // 2) + 1 for i in range(comb_length))
    response = check_answer_adv_algo(solution, guess)
    tries +=1
    if response == (comb_length,0) :
        return tries
    else :
        while True :
            S_possible = sort(S_possible, guess, response)
            guess = minimax(S_complet, S_possible)
            response = check_answer_adv_algo(solution, guess)
            tries +=1
            if response == (comb_length,0):
                return tries


def launch_knuth_algorithm_solver(nb_simulations, settings, progress_callback=None) :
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
            progress_callback("Knuth Algorithm Solver", progress)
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

    delta_time, average_delta_time, average_tries, min_tries, max_tries, _ = launch_knuth_algorithm_solver(nb_simulations, {"length": 4, "nb_colors": 6, "repetitions": True, "seed_bool": False, "seed": None})
    print(f"Results of {nb_simulations} simulations using the Knuth Algorithm Solver")
    print(f"Total time spent : {delta_time}")
    print(f"Time spent on 1 simulation on average : {average_delta_time}")
    print(f"Average number of tries : {average_tries}")
    print(f"Least number of tries : {min_tries}")
    print(f"Greatest number of tries : {max_tries}")