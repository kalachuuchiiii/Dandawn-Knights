import pygame_widgets
from pygame_widgets.button import Button
from constants import BUTTON_WIDTH, BUTTON_HEIGHT, X_CENTER, Y_CENTER

def on_start_click():
    print("Clicked")
    
def create_start_button(screen, on_start_click=on_start_click):
    return Button(
        screen,
        X_CENTER - BUTTON_WIDTH // 2,
        Y_CENTER - BUTTON_HEIGHT // 2,
        BUTTON_WIDTH,
        BUTTON_HEIGHT,
        text="Start",
        fontSize=28,
        inactiveColour=(45, 45, 55),
        hoverColour=(85, 85, 110),
        pressedColour=(25, 120, 90),
        textColour=(255, 255, 255),
        radius=8,
        onClick=on_start_click,
        )

def create_pvp_button(screen, on_start_click=on_start_click):
    return Button(
        screen,
        X_CENTER - BUTTON_WIDTH // 2,
        Y_CENTER - BUTTON_HEIGHT // 2,
        BUTTON_WIDTH,
        BUTTON_HEIGHT,
        text="1V1",
        fontSize=28,
        inactiveColour=(45, 45, 55),
        hoverColour=(85, 85, 110),
        pressedColour=(25, 120, 90),
        textColour=(255, 255, 255),
        radius=8,
        onClick=on_start_click,
        )