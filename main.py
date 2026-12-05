import pygame
pygame.init()
from settings import SCREEN_WIDTH, SCREEN_HEIGHT
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
import pygame_widgets


from features.home.components.start_button import create_start_button, create_pvp_button
from utils import create_player
from common import load_sprite, load_gif
from data import characters, character_instances
from entities.character import Character
from state import p1, p2, mode, select_turn


running = True

pygame.display.set_caption("VS DANDO")
clock = pygame.time.Clock()

background_frames = load_gif("assets/gifs/mainbg.gif")
current_frame = 0
last_update = pygame.time.get_ticks()
frame_delay = 60  # milliseconds



def on_pvp_click():
    global mode
    mode = 'select-character'

def on_start_click():
    global mode
    mode = 'game'

pvp_button = create_pvp_button(screen, on_pvp_click)
pvp_button.hide()
start_button = create_start_button(screen, on_start_click)
start_button.hide()

while running:
    events = pygame.event.get()
    
    

    for event in events:
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                for value in character_instances:
                    if value.rect.collidepoint(event.pos):
                        if select_turn == 'p1':
                            p1 = create_player(value.name, 'p1')
                            select_turn = 'p2'
                        elif select_turn == 'p2':
                            p2 = create_player(value.name, 'p2')
                            select_turn = 'p1'
                            

    screen.fill((0, 0, 0))
    current_time = pygame.time.get_ticks()

    if current_time - last_update >= frame_delay:
        current_frame = (current_frame + 1) % len(background_frames)
        last_update = current_time

    screen.blit(background_frames[current_frame], (0, 0))


    if mode == 'game' and p1 and p2:
        start_button.hide()
        keys = pygame.key.get_pressed()
        p1.set_opponent(p2)
        p2.set_opponent(p1)
        p1.draw(screen)
        p2.draw(screen)

        p1.listen(screen.get_rect(), keys)
        p2.listen(screen.get_rect(), keys)

    elif mode == 'select-character':
        pvp_button.hide()
  
        if p1:
            screen.blit(load_sprite(p1.design_filename, p1.width * 4, p1.height * 4), (0, 0))

        if p2: 
            screen.blit(load_sprite(p2.design_filename, p2.width * 4, p2.height * 4), (SCREEN_WIDTH - p2.width * 4, 0))
        if p1 and p2:
            start_button.show()
        
        for character in character_instances:
            character.draw(screen)

    elif mode == 'option':
        pvp_button.show()

        

    pygame_widgets.update(events)

    pygame.display.flip()
    clock.tick(120)

pygame.quit()

