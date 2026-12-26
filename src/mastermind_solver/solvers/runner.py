import random as rd
import time

def run_simulation(name, play, nb_simulations, settings, progress_callback=None):
    rng = rd.Random(settings["seed"]) if settings["seed_bool"] else rd.Random()
    length, nb_colors, repetitions= settings["length"], settings["nb_colors"], settings["repetitions"]

    tries_list = []
    last_percent = -1
    start = time.time()
    for i in range(nb_simulations):
        tries_list.append(play(length, nb_colors, repetitions, rng))
        percent = (i+1)*100 // nb_simulations
        if progress_callback and percent != last_percent:
            progress_callback(name, percent)
            last_percent = percent

    end = time.time()
    total_time = end - start

    return (total_time, total_time/nb_simulations, sum(tries_list)/nb_simulations,
            min(tries_list), max(tries_list), tries_list)