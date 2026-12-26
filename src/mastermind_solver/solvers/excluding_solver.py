from .filtering import play_by_filtering
from ..core.rules import first_guess_cycle

play = play_by_filtering(first_guess_cycle, lambda all_codes, possible: possible[0])