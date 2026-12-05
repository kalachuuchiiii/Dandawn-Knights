import pygame
pygame.init()
import pygame_widgets

from constants import WIDTH, HEIGHT
from features.home.components.start_button import create_start_button
from utils import create_player

running = True
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("VS DANDO")
clock = pygame.time.Clock()

mode = 'select'

def on_start_click():
    global mode
    mode = 'game'
button = create_start_button(screen, on_start_click)


p1 = create_player('steve', 'p1')
p2 = create_player('siege', 'p2')
p1.set_opponent(p2)
p2.set_opponent(p1)

while running:
    events = pygame.event.get()
    for event in events:
        if event.type == pygame.QUIT:
            running = False

    screen.fill((0, 0, 0))

    if(mode == 'game'):
        keys = pygame.key.get_pressed()
        p1.draw(screen)
        p2.draw(screen)

        p1.listen(screen.get_rect(), keys)
        p2.listen(screen.get_rect(), keys)

    elif(mode == 'select'):
        pygame_widgets.update(events)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()

