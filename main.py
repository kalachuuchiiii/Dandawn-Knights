import pygame
pygame.init()
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, PLATFORM_HEIGHT
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

from hud import draw_hud, draw_game_over, P1_COLOR, P2_COLOR, WHITE
from screens import MenuScreen, SelectScreen
from data import characters, character_large_icons
from state import mode, player_1, player_2, preparation_state
from entities import Controls, PlayerState, PreparationState
from common import load_frame


pygame.display.set_caption("Dandawn Arena")
clock = pygame.time.Clock()
running = True

MUSIC_VOLUME = 0.4  
try:
    pygame.mixer.music.load("assets/sounds/littleroot.mp3")
    pygame.mixer.music.set_volume(MUSIC_VOLUME)
    pygame.mixer.music.play(-1)   # -1 = loop forever
except pygame.error as e:         # missing file or no audio device: keep the game running
    print(f"Could not play music: {e}")
result = None

default_map = load_frame(('images', 'jungle.jpg'), SCREEN_WIDTH, SCREEN_HEIGHT)

menu_screen = MenuScreen()
select_screen = SelectScreen(characters, character_large_icons)


def open_preparation():
    global mode, preparation_state
    preparation_state = PreparationState()
    mode = 'preparation'


def both_picked() -> bool:
    return bool(preparation_state and preparation_state.p1_pick and preparation_state.p2_pick)


def start_battle():
    global mode, player_1, player_2
    p1_pick = preparation_state.p1_pick
    p2_pick = preparation_state.p2_pick
    player_1 = PlayerState(x=20, y=SCREEN_HEIGHT - PLATFORM_HEIGHT - p1_pick.height, character=p1_pick, color=P1_COLOR,
                           controls=Controls(left=pygame.K_a, right=pygame.K_d, jump=pygame.K_w, skills=(pygame.K_v, pygame.K_b)))
    player_2 = PlayerState(x=SCREEN_WIDTH - p2_pick.width - 20, y=SCREEN_HEIGHT - PLATFORM_HEIGHT - p2_pick.height, character=p2_pick, color=P2_COLOR,
                           controls=Controls(left=pygame.K_LEFT, right=pygame.K_RIGHT, jump=pygame.K_UP, skills=(pygame.K_o, pygame.K_p)))
    mode = 'battle'


def check_game_over():
    global mode, result
    p1_dead = player_1.health <= 0
    p2_dead = player_2.health <= 0
    if not (p1_dead or p2_dead):
        return

    if p1_dead and p2_dead:                      # both hit on the same frame
        result = ("DRAW", WHITE, "")
    elif p2_dead:
        result = ("PLAYER 1 WINS", P1_COLOR, player_1.character.name.upper())
    else:
        result = ("PLAYER 2 WINS", P2_COLOR, player_2.character.name.upper())

    player_1.projectiles.clear()
    player_2.projectiles.clear()
    mode = 'game_over'


while running:
    events = pygame.event.get()
    keys = pygame.key.get_pressed()
    mouse = pygame.mouse.get_pos()

    for event in events:
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if mode == 'menu':
                action = menu_screen.click(event.pos)
                if action == 'pvp':
                    open_preparation()
                elif action == 'quit':
                    running = False
            elif mode == 'preparation':
                action = select_screen.click(event.pos, preparation_state)
                if action == 'start':
                    start_battle()
                elif action == 'back':
                    mode = 'menu'
                elif action == 'clear':
                    preparation_state = PreparationState()

        elif event.type == pygame.KEYDOWN:
            if mode == 'preparation':
                if event.key == pygame.K_ESCAPE:
                    mode = 'menu'
                elif event.key == pygame.K_RETURN and both_picked():
                    start_battle()
            elif mode == 'game_over':
                if event.key == pygame.K_RETURN:
                    start_battle()                  
                elif event.key == pygame.K_ESCAPE:
                    preparation_state = None
                    mode = 'menu'

        if mode == 'battle' and player_1 and player_2:
            player_1.handle_event(event, player_2)
            player_2.handle_event(event, player_1)

    screen.blit(default_map, (0, 0))

    if mode == 'menu':
        menu_screen.draw(screen, mouse)

    elif mode == 'preparation':
        select_screen.draw(screen, preparation_state, mouse)

    elif mode == 'battle':
        player_1.listen(keys)
        player_2.listen(keys)

        player_1.update(screen, player_2)
        player_2.update(screen, player_1)

        player_1.draw(screen, player_2)
        player_2.draw(screen, player_1)
        draw_hud(screen, player_1, player_2)
        check_game_over()

    elif mode == 'game_over':
        player_1.draw(screen, player_2)          
        player_2.draw(screen, player_1)
        draw_hud(screen, player_1, player_2)
        draw_game_over(screen, *result)

    pygame.display.flip()
    clock.tick(120)

pygame.quit()