import pygame
from utils import load_sprite

def create_character(screen, player_ingame_state):
    sprite = load_sprite(player_ingame_state["filename"])

    rect = pygame.Rect(
        player_ingame_state["x"],
        player_ingame_state["y"],
        sprite.get_width(),
        sprite.get_height()
    )

    screen.blit(sprite, rect)

    return rect