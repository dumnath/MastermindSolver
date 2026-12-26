ENTROPY = """The Entropy Solver is a more complex algorithm that uses an entropy-based strategy to find the secret code.
It starts with an initial guess, and then uses the feedback from that guess to eliminate all impossible combinations from the set of possible combinations. To find the next guess, it evaluates all possible guesses and selects the one that maximizes the expected information gain, based on the feedback it could receive.
This approach is currently the most efficient algorithm, in terms of the number of tries needed to solve."""

EXCLUDING_RANDOM = """The Excluding Random Solver is a simple algorithm that generates random combinations until it finds the correct one, like the Random Solver.
However, it keeps track of the combinations it has already tried and excludes them from future attempts. This makes it more efficient than the Random Solver, as it avoids repeating the same combinations."""

EXCLUDING_SIX_COLORS = """The Excluding Six Colors Solver is an algorithm that uses the same strategy as the Six Colors Solver to solve the Mastermind game.
However, it also keeps track of the previously tried combinations and excludes them from future attempts. This makes it more efficient than the Six Colors Solver and also the fastest of all the solvers."""

EXCLUDING = """The Excluding Solver is a quite simple algorithm to find the secret code. It starts with an initial guess, and then uses the feedback from that guess to eliminate all impossible combinations from the set of possible combinations. The next guess is then randomly selected from the remaining possibilities.
This approach is more efficient than the Random Solver, in terms of the number of tries needed to solve the Mastermind game, but it is also slower than the random solvers."""

KNUTH_ALGORITHM = """The Knuth Algorithm Solver is a more complex algorithm that uses a minimax strategy to find the secret code.
It starts with an initial guess, and then uses the feedback from that guess to eliminate all impossible combinations from the set of possible combinations. To find the next guess, it evaluates all possible guesses and selects the one that minimizes the maximum number of remaining possibilities, based on the feedback it could recieve.
This approach is currently one of the most efficient algorithms, in terms of the number of tries needed to solve the Mastermind game (5 max), but it is also the slowest of all, due to the complexity of the calculations involved in determining the next guess."""

RANDOM = """The Random Solver is a simple algorithm that generates random combinations until it finds the correct one.
It does not use any strategy or logic to narrow down the possibilities, and therefore it is not very efficient but quite fast. However, it can be useful for testing purposes or as a baseline for comparison with more advanced algorithms."""

SIX_COLORS = """The Six Colors Solver is an algorithm that uses a specific strategy to solve the Mastermind game. It first tests each color individually to determine which colors are present in the secret code.
Once it has indentified the colors, it randomly shuffles the identified colors to find the correct combination. This approach is way more efficient than the Random Solver, in terms of the number of tries needed to find the correct combination, and is also faster than the random solvers."""