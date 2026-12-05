
import pygame
from entities.character import Character
from settings import SCREEN_HEIGHT, SCREEN_WIDTH

#name, width, height, walking_distance, jumping_power
characters = {
    "steve": ("Steve", 60, 85, 5, -15, "character1.png"),
    "siege": ("Siege", 65, 85, 4, -13, "character2.png"),
    "hutao": ("Hutao", 80, 80, 4, -18, "c3.png")
}

steve = Character('Steve', 100, SCREEN_HEIGHT - characters["steve"][2], characters["steve"][1], characters["steve"][2], 'character1.png')
siege = Character('Siege', 300, SCREEN_HEIGHT - characters["siege"][2], characters["siege"][1], characters["siege"][2], 'character2.png')
hutao = Character('Hutao', 600, SCREEN_HEIGHT - characters["hutao"][2], characters["hutao"][1], characters["hutao"][2], 'c3.png')


character_instances = [
    steve,
    siege,
    hutao
]