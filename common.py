import pygame
from pathlib import Path
from PIL import Image, ImageSequence
from settings import SCREEN_HEIGHT, SCREEN_WIDTH

def load_frame(filenames: tuple[str, ...], width: int, height: int):
  BASE_DIR = Path(__file__).resolve().parent
  a, b = filenames
  sprite = pygame.image.load(BASE_DIR / "assets" / a / b ).convert_alpha()
  sprite = pygame.transform.scale(sprite, (width, height))
  return sprite

def get_sprite_size_by_filename(filename: str):
    sizes: tuple[int, ...] = tuple(map(int, filename.replace('.png', '').split('-')[1].split('x')))

    #(width, height)
    return sizes 


def load_sprites(sprites: tuple[str, ...]):
    return tuple(map(lambda sprite: load_frame(('sprites', sprite), *get_sprite_size_by_filename(sprite)), sprites))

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
