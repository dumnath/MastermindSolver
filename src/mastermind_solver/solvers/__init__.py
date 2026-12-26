from functools import partial

from . import descriptions as d
from . import random_solver, six_colors_solver, excluding_solver, knuth_algorithm, entropy_solver
from .runner import run_simulation

class Solver:
    def __init__(self, name, description, color, play):
        self.name = name
        self.description = description
        self.color = color
        self.play = play

    def run(self, nb_simulations, settings, progress_callback=None):
        return run_simulation(self.name, self.play, nb_simulations, settings, progress_callback)


SOLVERS = {s.name: s for s in (Solver("Random Solver", d.RANDOM, "blue", random_solver.play), 
                               Solver("Excluding Random Solver", d.EXCLUDING_RANDOM, "yellow", partial(random_solver.play, exclude=True)),
                               Solver("Six Colors Solver", d.SIX_COLORS, "red", six_colors_solver.play),
                               Solver("Excluding Six Colors Solver", d.EXCLUDING_SIX_COLORS, "green", partial(six_colors_solver.play, exclude=True)),
                               Solver("Excluding Solver", d.EXCLUDING, "cyan", excluding_solver.play),
                               Solver("Knuth Algorithm Solver", d.KNUTH_ALGORITHM, "orange", knuth_algorithm.play),
                               Solver("Entropy Solver", d.ENTROPY, "purple", entropy_solver.play))}