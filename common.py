import pygame
from pathlib import Path
from PIL import Image, ImageSequence
from settings import SCREEN_HEIGHT, SCREEN_WIDTH

def load_sprite(filename, width, height):
  BASE_DIR = Path(__file__).resolve().parent
  sprite = pygame.image.load(BASE_DIR / "assets" / "images" / filename).convert_alpha()
  sprite = pygame.transform.smoothscale(sprite, (width, height))
  return sprite

  from PIL import Image, ImageSequence

def load_gif(filename):
    gif = Image.open(filename)
    frames = []

    for frame in ImageSequence.Iterator(gif):
        frame = frame.convert("RGBA")
        frame = frame.resize((SCREEN_WIDTH, SCREEN_HEIGHT))

        pygame_image = pygame.image.fromstring(
            frame.tobytes(),
            frame.size,
            frame.mode
        )

        frames.append(pygame_image)

    return frames
