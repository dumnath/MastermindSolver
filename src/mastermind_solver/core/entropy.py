from .rules import feedback
from math import log2

def entropy(S, guess) :
    groups = {}
    for code in S :
        response = feedback(code, guess)
        groups[response] = groups.get(response, 0) + 1

    n = len(S)
    h = 0
    for count in groups.values() :
        p = count / n
        h -= p * log2(p)
    return h

def best_entropy_guess(S_complet, S_possible) :
    if len(S_possible) <= 2 :
        return S_possible[0]
    ensemble = set(S_possible)
    return max(S_complet, key=lambda g: (entropy(S_possible, g), g in ensemble))