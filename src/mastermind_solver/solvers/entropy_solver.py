from .filtering import play_by_filtering
from ..core.entropy import best_entropy_guess
from ..core.rules import first_guess_cycle

play = play_by_filtering(first_guess_cycle, best_entropy_guess)