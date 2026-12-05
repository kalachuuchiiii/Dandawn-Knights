import pygame
from pathlib import Path

def load_sprite(filename, width, height):
  BASE_DIR = Path(__file__).resolve().parent
  sprite = pygame.image.load(BASE_DIR / "assets" / "images" / filename).convert_alpha()
  sprite = pygame.transform.smoothscale(sprite, (width, height))
  return sprite
