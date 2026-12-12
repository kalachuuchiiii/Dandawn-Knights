
import pygame
from common import load_frame
from entities import Character, Skill
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, PLATFORM_HEIGHT


# PROJECTILE SKILLS


# PROJECTILE SKILLS
toilet = Skill(
    name="Toilet",
    kind='projectile',
    cooldown_ms=2200,
    damage=30,
    projectile_speed=5,
    projectile_vy=-11,
    duration_ms=2200,
    image=load_frame(('sprites', 'toilet.png'), 100, 100),
)

log = Skill(
    name="Log",
    kind='projectile',
    cooldown_ms=2500,
    damage=35,
    projectile_speed=4,
    projectile_vy=-10,
    duration_ms=2500,
    image=load_frame(('sprites', 'log.png'), 100, 100),
)

stone = Skill(
    name="Stone",
    kind='projectile',
    cooldown_ms=1700,
    damage=25,
    projectile_speed=6,
    projectile_vy=-12,
    duration_ms=2000,
    image=load_frame(('sprites', 'stone.png'), 150, 100),
)

fish = Skill(
    name="Fish",
    kind='projectile',
    cooldown_ms=1800,
    damage=30,
    projectile_speed=6,
    projectile_vy=-12,
    duration_ms=2000,
    image=load_frame(('sprites', 'fish.png'), 100, 100),
)

bag = Skill(
    name="Bag",
    kind='projectile',
    cooldown_ms=2500,
    damage=25,
    projectile_speed=4,
    projectile_vy=-11,
    duration_ms=2500,
    image=load_frame(('sprites', 'bag.png'), 100, 100),
)

cow = Skill(
    name="Cow",
    kind='projectile',
    cooldown_ms=3000,
    damage=35,
    projectile_speed=3.5,
    projectile_vy=-10,
    duration_ms=3000,
    image=load_frame(('sprites', 'cow.png'), 100, 100),
)

meteor = Skill(
    name="Meteor",
    kind='projectile',
    cooldown_ms=2800,
    damage=30,
    projectile_speed=5,
    projectile_vy=-14,
    duration_ms=2500,
    image=load_frame(('sprites', 'meteor.png'), 100, 100),
)

tv = Skill(
    name="TV",
    kind='projectile',
    cooldown_ms=3200,
    damage=35,
    projectile_speed=3.5,
    projectile_vy=-13,
    duration_ms=3000,
    image=load_frame(('sprites', 'tv.png'), 100, 100),
)

# CHARACTERS

characters: dict[str, Character] = {
    "golem": Character(
        name='Golem',
        width=70,
        height=100,
        speed=3,
        jump_strength=-10,
        max_health=200,
        skills=(log, stone),
        icon=load_frame(('sprites', 'stonegolem.png'), 90, 100),
        image=load_frame(('sprites', 'stonegolem.png'), 90, 100),
    ),

    "skeleton": Character(
        name='Skeleton',
        width=75,
        height=90,
        speed=5,
        jump_strength=-12,
        max_health=200,
        skills=(fish, bag),
        icon=load_frame(('sprites', 'skeleton.png'), 75, 90),
        image=load_frame(('sprites', 'skeleton.png'), 75, 90),
    ),

    "minotaur": Character(
        name='Minotaur',
        width=80,
        height=100,
        speed=3,
        jump_strength=-12,
        max_health=200,
        skills=(cow, meteor),
        icon=load_frame(('sprites', 'purplerhino.png'), 90, 100),
        image=load_frame(('sprites', 'purplerhino.png'), 90, 100),
    ),

    "ogre": Character(
        name='Ogre',
        width=75,
        height=100,
        speed=3.5,
        jump_strength=-10,
        max_health=200,
        skills=(tv, toilet),
        icon=load_frame(('sprites', 'ogre.png'), 90, 100),
        image=load_frame(('sprites', 'ogre.png'), 90, 100),
    ),
}


# CHARACTER SELECTION

def get_char_opt(item: tuple[int, tuple[str, Character]]):
    idx, pair = item
    key, value = pair

    return {
        'name': key,
        'icon': value.icon,
        'rect': pygame.Rect(
            idx * (SCREEN_WIDTH // 4),
            SCREEN_HEIGHT - value.height - PLATFORM_HEIGHT,
            value.width,
            value.height
        )
    }


character_options = list(map(get_char_opt, enumerate(characters.items())))


# LARGE CHARACTER ICONS

character_large_icons = {
    name.lower(): pygame.transform.scale(
    character.icon,
    (
        character.icon.get_width() * 3,
        character.icon.get_height() * 3
    )
    )
    for name, character in characters.items()
}
