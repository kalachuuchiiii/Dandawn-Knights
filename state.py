import pygame
from constants import PLAYER_WIDTH, PLAYER_HEIGHT, WIDTH, HEIGHT, PLAYER_OFFSET



p1_ingame_state = {
    "x": PLAYER_OFFSET,
    "y": HEIGHT - PLAYER_HEIGHT - PLAYER_OFFSET,
    "vy": 0,
    "filename": "player1.png",
    "keys": {
        "jump": pygame.K_w,
        "right": pygame.K_d,
        "down": pygame.K_s,
        "left": pygame.K_a,
    },
}

p2_ingame_state = {
    "x": WIDTH - PLAYER_WIDTH - PLAYER_OFFSET,
    "y": HEIGHT - PLAYER_HEIGHT - PLAYER_OFFSET,
    "vy": 0,
    "filename": "player2.png",
    "keys": {
        "jump": pygame.K_UP,
        "right": pygame.K_RIGHT,
        "down": pygame.K_DOWN,
        "left": pygame.K_LEFT,
    },
}

p1 = None
p2 = None
mode = 'option'
select_turn = 'p1'
