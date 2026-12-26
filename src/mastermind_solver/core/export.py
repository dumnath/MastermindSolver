import csv
import datetime
import json
from .stats import interquartile_range, median, quartiles, standard_deviation, variance

def general_infos(settings, nb_simulations):
    return {"Date": datetime.date.today().strftime("%d-%m-%Y"),
            "Number of games": nb_simulations,
            "Code length": settings["length"],
            "Number of colors": settings["nb_colors"],
            "Repetitions": settings["repetitions"],
            "Seed used": settings["seed"] if settings["seed_bool"] else "None"}


def solver_stats(solver_name, result):
    delta_time, average_delta_time, average_tries, min_tries, max_tries, tries_list = result
    return {"Name": solver_name,
            "Total time": delta_time,
            "Average time": average_delta_time,
            "Average guesses": average_tries,
            "Min guesses": min_tries,
            "Max guesses": max_tries,
            "Median": median(tries_list),
            "Quartiles": quartiles(tries_list),
            "Interquartile range": interquartile_range(tries_list),
            "Standard deviation": standard_deviation(tries_list),
            "Variance": variance(tries_list)}


def simulation_json(settings, nb_simulations, solver_name, result):
    return {"Simulation": {"General Infos": general_infos(settings, nb_simulations),
                           "Solvers": solver_stats(solver_name, result)}}


def comparison_json(settings, nb_simulations, results):
    return {"Comparison": {"General Infos": general_infos(settings, nb_simulations),
                           "Solvers": [solver_stats(name, result) for name, result in results.items()]}}


def simulation_rows(settings, nb_simulations, solver_name, result):
    return [{**general_infos(settings, nb_simulations), **solver_stats(solver_name, result)}]


def comparison_rows(settings, nb_simulations, results):
    return [{**general_infos(settings, nb_simulations), **solver_stats(name, result)}
            for name, result in results.items()]


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)