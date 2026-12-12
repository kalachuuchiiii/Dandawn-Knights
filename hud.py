
import pygame
from settings import SCREEN_WIDTH

BAR_W, BAR_H = 300, 26
MARGIN = 24
SLOT = 42
SLOT_GAP = 8

CAST_LABEL_MS = 1500

# Colors
BLACK = (12, 12, 18)
DARK = (30, 30, 42)
BORDER = (220, 220, 220)
WHITE = (245, 245, 245)
GRAY = (100, 100, 115)

P1_COLOR = (70, 190, 255)
P2_COLOR = (255, 95, 105)

HEALTH_COLOR = (90, 220, 110)
HEALTH_LOW = (235, 65, 65)

_font_cache = {}

_dim_cache = {}

def draw_text_centered(screen, text, cx, y, size=30, color=WHITE):
    surface = get_font(size).render(text, False, color)
    screen.blit(surface, surface.get_rect(midtop=(cx, y)))


def draw_game_over(screen, title, color, subtitle=''):
    size = screen.get_size()
    if size not in _dim_cache:  
        dim = pygame.Surface(size, pygame.SRCALPHA)
        dim.fill((0, 0, 0, 170))
        _dim_cache[size] = dim
    screen.blit(_dim_cache[size], (0, 0))

    cx, cy = size[0] // 2, size[1] // 2
    draw_text_centered(screen, title, cx, cy - 80, size=64, color=color)
    if subtitle:
        draw_text_centered(screen, subtitle, cx, cy - 10, size=30)

    if (pygame.time.get_ticks() // 500) % 2 == 0:   # blinking prompt
        draw_text_centered(screen, "ENTER - REMATCH", cx, cy + 50, size=20)
    draw_text_centered(screen, "ESC - MENU", cx, cy + 80, size=20, color=GRAY)

def get_font(size=10):
    if size not in _font_cache:
        _font_cache[size] = pygame.font.Font(
            "assets/fonts/nine-by-five.ttf",
            size
        )
    return _font_cache[size]


def draw_text(screen, text, x, y, size=30, color=WHITE,align_right=False):
    surface = get_font(size).render(text, False, color)

    rect = None 
    if align_right:
        rect = surface.get_rect(topright=(x, y))
    else:
        rect = surface.get_rect(topleft=(x, y))

    screen.blit(surface, rect)


def draw_panel(screen, rect, accent):
    # Outer border
    pygame.draw.rect(screen, BLACK, rect.inflate(6, 6))

    # Main panel
    pygame.draw.rect(screen, DARK, rect)

    # Accent top border
    pygame.draw.rect(
        screen,
        accent,
        (rect.x, rect.y, rect.width, 4)
    )

    # Outer outline
    pygame.draw.rect(screen, BORDER, rect, 2)


def draw_health_bar(screen, player, x, accent,
                    align_right=False):

    y = MARGIN + 26

    rect = pygame.Rect(x, y, BAR_W, BAR_H)

    # Background
    pygame.draw.rect(screen, BLACK, rect)

    # Health ratio
    ratio = max(0, min(1, player.health / player.character.max_health))

    fill_width = int(BAR_W * ratio)

    if align_right:
        fill_rect = pygame.Rect(
            rect.right - fill_width,
            rect.y,
            fill_width,
            BAR_H
        )
    else:
        fill_rect = pygame.Rect(
            rect.x,
            rect.y,
            fill_width,
            BAR_H
        )

    color = HEALTH_LOW if ratio <= 0.25 else HEALTH_COLOR

    pygame.draw.rect(screen, color, fill_rect)

    segment_width = 10

    for segment_x in range(
        rect.left + segment_width,
        rect.right,
        segment_width
    ):
        pygame.draw.line(
            screen,
            (0, 0, 0),
            (segment_x, rect.top),
            (segment_x, rect.bottom - 1),
            1
        )

    pygame.draw.rect(screen, WHITE, rect, 2)

    if align_right:
        pygame.draw.line(
            screen, accent,
            (rect.right - 3, rect.top),
            (rect.right - 3, rect.bottom),
            3
        )
    else:
        pygame.draw.line(
            screen, accent,
            (rect.left + 2, rect.top),
            (rect.left + 2, rect.bottom),
            3
        )


def draw_player_header(screen, player, x, accent,
                       align_right=False):

    y = MARGIN

    name = player.character.name.upper()

    draw_text(
        screen,
        name,
        x + BAR_W if align_right else x,
        y,
        size=30,
        color=accent,
        align_right=align_right
    )


def draw_skill_slots(screen, player, x, accent,
                     align_right=False):

    y = MARGIN + 26 + BAR_H + 14

    for index, skill in enumerate(player.character.skills):

        offset = index * (SLOT + SLOT_GAP)

        slot_x = (
            x + BAR_W - SLOT - offset
            if align_right
            else x + offset
        )

        rect = pygame.Rect(slot_x, y, SLOT, SLOT)

        pygame.draw.rect(screen, BLACK, rect.inflate(4, 4))
        pygame.draw.rect(screen, DARK, rect)

        ratio = max(0, min(1, player.cooldown_ratio(index)))

        if ratio > 0:
            overlay_height = int(SLOT * ratio)

            overlay = pygame.Surface(
                (SLOT, overlay_height),
                pygame.SRCALPHA
            )

            overlay.fill((0, 0, 0, 190))

            screen.blit(
                overlay,
                (rect.x, rect.bottom - overlay_height)
            )

        draw_text(
            screen,
            str(index + 1),
            rect.centerx - 3,
            rect.y + 13,
            size=20,
            color=GRAY if ratio > 0 else WHITE
        )

        pygame.draw.rect(screen, accent, rect, 2)


def draw_cast_notification(screen, player, x, accent,
                           align_right=False):

    age = pygame.time.get_ticks() - player.last_cast_time

    if not player.last_cast_name or age >= CAST_LABEL_MS:
        return

    alpha = int(255 * (1 - age / CAST_LABEL_MS))

    text = f"USED {player.last_cast_name.upper()}"

    surface = get_font(20).render(text, False, accent)
    surface.set_alpha(alpha)

    if align_right:
        rect = surface.get_rect(
            topright=(x + BAR_W, MARGIN + 26 + BAR_H + 14 + SLOT + 14)
        )
    else:
        rect = surface.get_rect(
            topleft=(x, MARGIN + 26 + BAR_H + 14 + SLOT + 14)
        )

    screen.blit(surface, rect)


def draw_player_hud(screen, player, x, accent,
                    align_right=False):

    draw_player_header(
        screen, player, x, accent, align_right
    )

    draw_health_bar(
        screen, player, x, accent, align_right
    )

    draw_skill_slots(
        screen, player, x, accent, align_right
    )

    draw_cast_notification(
        screen, player, x, accent, align_right
    )


def draw_hud(screen, p1, p2):

    x1 = MARGIN
    x2 = SCREEN_WIDTH - BAR_W - MARGIN

    draw_player_hud(
        screen, p1, x1, P1_COLOR
    )

    draw_player_hud(
        screen, p2, x2, P2_COLOR,
        align_right=True
    )
