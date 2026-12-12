
from constants import WIDTH, HEIGHT
from settings import SCREEN_HEIGHT
from data import characters
from entities.player import Player

def is_element_within_bounds(pos, size):
    (x, y) = pos
    (width, height) = size

    if x < 0 or y < 0:
        return False

    if x + width > WIDTH or y + height > HEIGHT:
        return False

    return True


def create_player(name, player_slot):
    _, width, height, step_distance, jump_power, design_filename = characters[name.lower()]
    player = Player(player_slot, name, width, height, step_distance, jump_power, design_filename)
    return player



