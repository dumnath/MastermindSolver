import json
from mastermind_solver.config import find_path

with open(find_path("Configurations/texts.json"), "r", encoding="UTF-8") as file :
    TEXTS = json.load(file)