import pygame
from common import load_sprite 

class Character:
    def __init__(self, name, x, y, width, height, design_filename):
        self.name = name
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.design_filename = design_filename
        self.rect = pygame.Rect(self.x, self.y, width, height)
        self.sprite = load_sprite(design_filename, width, height)

    def draw(self, screen):
        screen.blit(self.sprite, self.rect)