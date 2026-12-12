"""Menu and character-select screens for Dandawn Arena."""
from dataclasses import dataclass
import pygame
from settings import SCREEN_WIDTH, SCREEN_HEIGHT
from hud import get_font, BLACK, DARK, BORDER, WHITE, GRAY, P1_COLOR, P2_COLOR

LIGHT = (55, 55, 75)        
SUBTLE = (175, 175, 190)    
GOLD = (255, 210, 80)

P1_KEYS = ('V', 'B')     
P2_KEYS = ('O', 'P')

_overlays = {}
_scaled = {}


def centered(cx, cy, w, h) -> pygame.Rect:
    rect = pygame.Rect(0, 0, w, h)
    rect.center = (cx, cy)
    return rect

def draw_label(screen, text, pos, size=24, color=WHITE, anchor='topleft', shadow=True):
    font = get_font(size)
    surface = font.render(text, False, color)
    rect = surface.get_rect(**{anchor: pos})
    if shadow:
        offset = max(2, size // 12)
        screen.blit(font.render(text, False, BLACK), rect.move(offset, offset))
    screen.blit(surface, rect)
    return rect


def fit_size(text, max_width, size):
    while size > 8 and get_font(size).size(text)[0] > max_width:
        size -= 2
    return size


def dim(screen, alpha):
    key = (screen.get_size(), alpha)
    if key not in _overlays:
        overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, alpha))
        _overlays[key] = overlay
    screen.blit(_overlays[key], (0, 0))


def scaled(image, size, flip=False):
    key = (id(image), size, flip)
    if key not in _scaled:
        result = pygame.transform.scale(image, size)
        if flip:
            result = pygame.transform.flip(result, True, False)
        _scaled[key] = result
    return _scaled[key]


def draw_panel(screen, rect, accent=None):
    pygame.draw.rect(screen, BLACK, rect.inflate(8, 8))
    pygame.draw.rect(screen, DARK, rect)
    if accent:
        pygame.draw.rect(screen, accent, (rect.x, rect.y, rect.width, 5))
    pygame.draw.rect(screen, BORDER, rect, 2)


@dataclass
class Button:
    label: str
    rect: pygame.Rect
    accent: tuple = WHITE
    enabled: bool = True

    def hit(self, pos) -> bool:
        return self.enabled and self.rect.collidepoint(pos)

    def draw(self, screen, mouse, size=26):
        hover = self.enabled and self.rect.collidepoint(mouse)

        pygame.draw.rect(screen, BLACK, self.rect.inflate(8, 8))
        pygame.draw.rect(screen, LIGHT if hover else DARK, self.rect)

        if hover:
            border, color, text = self.accent, self.accent, f"> {self.label} <"
        elif self.enabled:
            border, color, text = BORDER, WHITE, self.label
        else:
            border, color, text = GRAY, GRAY, self.label
        pygame.draw.rect(screen, border, self.rect, 3 if hover else 2)
        draw_label(screen, text, self.rect.center, size, color, 'center', shadow=self.enabled)


# ------------------------------------------------------------------- menu

class MenuScreen:
    def __init__(self):
        cx = SCREEN_WIDTH // 2
        y = int(SCREEN_HEIGHT * 0.52)
        w, h, gap = 380, 62, 18
        self.buttons = {
            'pvp': Button("PLAYER VS PLAYER", centered(cx, y, w, h), P1_COLOR),
            'quit': Button("QUIT", centered(cx, y + h + gap, w, h), P2_COLOR),
        }

    def click(self, pos):
        for name, button in self.buttons.items():
            if button.hit(pos):
                return name
        return None

    def draw(self, screen, mouse):
        dim(screen, 120)
        cx = SCREEN_WIDTH // 2

        # title: two colours, auto-sized to fit the window
        left, right = "DANDAWN", "ARENA"
        size = fit_size(f"{left} {right}", int(SCREEN_WIDTH * 0.8), 96)
        font = get_font(size)
        left_w = font.size(left + " ")[0]
        right_w, title_h = font.size(right)
        total = left_w + right_w
        x = cx - total // 2
        y = int(SCREEN_HEIGHT * 0.14)

        draw_label(screen, left, (x, y), size, P1_COLOR)
        draw_label(screen, right, (x + left_w, y), size, P2_COLOR)

        bar_y = y + title_h + 12
        half = total // 2
        pygame.draw.rect(screen, P1_COLOR, (x, bar_y, half, 6))
        pygame.draw.rect(screen, P2_COLOR, (x + half, bar_y, total - half, 6))
        draw_label(screen, "2-PLAYER ARENA BRAWL", (cx, bar_y + 20), 22, SUBTLE, 'midtop')

        for button in self.buttons.values():
            button.draw(screen, mouse)

        # controls cheat-sheet
        fy = SCREEN_HEIGHT - 70
        draw_label(screen, "P1   A/D MOVE   W JUMP   V B SKILLS", (cx, fy), 18, P1_COLOR, 'midtop')
        draw_label(screen, "P2   LEFT/RIGHT MOVE   UP JUMP   O P SKILLS", (cx, fy + 26), 18, P2_COLOR, 'midtop')


# ---------------------------------------------------------- character select

class SelectScreen:
    def __init__(self, characters, large_icons):
        self.characters = characters        # {"dawn": Character, ...}
        self.large_icons = large_icons      # {"dawn": Surface, ...}
        chars = list(characters.values())
        self.max_hp = max(c.max_health for c in chars) or 1
        self.max_speed = max(c.speed for c in chars) or 1
        self.max_jump = max(abs(c.jump_strength) for c in chars) or 1
        self._layout()

    def _layout(self):
        W, H, m = SCREEN_WIDTH, SCREEN_HEIGHT, 24
        panel_w = min(300, int(W * 0.27))
        top, bottom = int(H * 0.20), int(H * 0.82)

        self.p1_panel = pygame.Rect(m, top, panel_w, bottom - top)
        self.p2_panel = pygame.Rect(W - m - panel_w, top, panel_w, bottom - top)

        area = pygame.Rect(self.p1_panel.right + 24, top,
                           self.p2_panel.left - self.p1_panel.right - 48, bottom - top)
        n, gap = len(self.characters), 20
        card_w = min(190, (area.w - gap * (n - 1)) // n)
        card_h = min(area.h, 260)
        x0 = area.centerx - (card_w * n + gap * (n - 1)) // 2
        y0 = area.centery - card_h // 2
        self.cards = [(key, pygame.Rect(x0 + i * (card_w + gap), y0, card_w, card_h))
                      for i, key in enumerate(self.characters)]

        by, gap = int(H * 0.91), 20
        widths = {'back': 160, 'clear': 160, 'start': 300}
        x = W // 2 - (sum(widths.values()) + gap * 2) // 2
        self.buttons = {}
        for name, label, accent in (('back', "BACK", P2_COLOR),
                                    ('clear', "CLEAR", GOLD),
                                    ('start', "START BATTLE", P1_COLOR)):
            w = widths[name]
            self.buttons[name] = Button(label, pygame.Rect(x, by - 26, w, 52), accent)
            x += w + gap

    def _sync(self, state):
        self.buttons['start'].enabled = bool(state.p1_pick and state.p2_pick)

    # -- input

    def click(self, pos, state):
        """Handles card picks itself; returns 'back' / 'clear' / 'start' for the buttons."""
        self._sync(state)
        for key, rect in self.cards:
            if rect.collidepoint(pos):
                state.pick(self.characters[key])
                return 'picked'
        for name, button in self.buttons.items():
            if button.hit(pos):
                return name
        return None

    # -- drawing

    def draw(self, screen, state, mouse):
        self._sync(state)
        dim(screen, 150)
        cx = SCREEN_WIDTH // 2
        both = bool(state.p1_pick and state.p2_pick)

        size = fit_size("CHOOSE YOUR FIGHTER", int(SCREEN_WIDTH * 0.8), 56)
        draw_label(screen, "CHOOSE YOUR FIGHTER", (cx, int(SCREEN_HEIGHT * 0.04)), size, WHITE, 'midtop')

        if both:
            msg, color = "READY!  PRESS ENTER OR START", GOLD
        elif state.picker == 'p1':
            msg, color = "PLAYER 1 - PICK YOUR FIGHTER", P1_COLOR
        else:
            msg, color = "PLAYER 2 - PICK YOUR FIGHTER", P2_COLOR
        draw_label(screen, msg, (cx, int(SCREEN_HEIGHT * 0.04) + size + 14), 24, color, 'midtop')

        self._draw_player_panel(screen, self.p1_panel, "PLAYER 1", P1_COLOR, state.p1_pick,
                                P1_KEYS, flip=False, active=(not both and state.picker == 'p1'))
        self._draw_player_panel(screen, self.p2_panel, "PLAYER 2", P2_COLOR, state.p2_pick,
                                P2_KEYS, flip=True, active=(not both and state.picker == 'p2'))

        for key, rect in self.cards:
            self._draw_card(screen, rect, self.characters[key], state, mouse)

        for button in self.buttons.values():
            button.draw(screen, mouse, size=24)

    def _draw_card(self, screen, rect, ch, state, mouse):
        hover = rect.collidepoint(mouse)
        r = rect.move(0, -6) if hover else rect
        p1, p2 = state.p1_pick is ch, state.p2_pick is ch

        pygame.draw.rect(screen, BLACK, r.inflate(8, 8))
        pygame.draw.rect(screen, LIGHT if hover else DARK, r)

        # portrait, scaled to fit the card
        icon = ch.icon
        s = min((r.w - 40) / icon.get_width(), (r.h - 100) / icon.get_height())
        size = (max(1, int(icon.get_width() * s)), max(1, int(icon.get_height() * s)))
        img = scaled(icon, size)
        screen.blit(img, img.get_rect(midtop=(r.centerx, r.y + 38)))

        draw_label(screen, ch.name.upper(), (r.centerx, r.bottom - 38), 26, WHITE, 'midtop')

        # border: picked by P1 / P2 / both / hover
        if p1 and p2:
            pygame.draw.rect(screen, P1_COLOR, r, 4)
            pygame.draw.rect(screen, P2_COLOR, r.inflate(-8, -8), 3)
        elif p1 or p2:
            pygame.draw.rect(screen, P1_COLOR if p1 else P2_COLOR, r, 4)
        else:
            pygame.draw.rect(screen, WHITE if hover else BORDER, r, 3 if hover else 2)

        if p1:
            self._badge(screen, "P1", (r.x + 8, r.y + 8), P1_COLOR)
        if p2:
            self._badge(screen, "P2", (r.right - 8 - 36, r.y + 8), P2_COLOR)

    @staticmethod
    def _badge(screen, text, topleft, color):
        rect = pygame.Rect(topleft, (36, 24))
        pygame.draw.rect(screen, color, rect)
        draw_label(screen, text, rect.center, 18, BLACK, 'center', shadow=False)

    def _draw_player_panel(self, screen, rect, title, accent, ch, keys, flip, active):
        pad = 16
        draw_panel(screen, rect, accent)
        if active:
            pygame.draw.rect(screen, accent, rect.inflate(16, 16), 3)
        draw_label(screen, title, (rect.centerx, rect.y + 16), 26, accent, 'midtop')

        icon_h = max(80, min(300, rect.h - 250))
        icon_w = icon_h * 192 // 300
        box = pygame.Rect(0, 0, icon_w, icon_h)
        box.midtop = (rect.centerx, rect.y + 56)

        if ch is None:
            pygame.draw.rect(screen, BLACK, box)
            pygame.draw.rect(screen, GRAY, box, 2)
            draw_label(screen, "?", box.center, 64, GRAY, 'center', shadow=False)
            draw_label(screen, "PICK A FIGHTER", (rect.centerx, box.bottom + 14), 20, SUBTLE, 'midtop')
            return

        large = self.large_icons.get(ch.name.lower(), ch.icon)
        screen.blit(scaled(large, (icon_w, icon_h), flip), box)

        y = box.bottom + 12
        draw_label(screen, ch.name.upper(), (rect.centerx, y), 30, WHITE, 'midtop')
        y += 44

        sx, sw = rect.x + pad, rect.w - pad * 2
        for name, ratio in (("HP", ch.max_health / self.max_hp),
                            ("SPD", ch.speed / self.max_speed),
                            ("JMP", abs(ch.jump_strength) / self.max_jump)):
            self._stat(screen, sx, y, sw, name, ratio, accent)
            y += 22

        y += 8
        for i, skill in enumerate(ch.skills):
            key = keys[i] if i < len(keys) else '?'
            draw_label(screen, f"[{key}] {skill.name.upper()}", (sx, y), 18, GOLD, shadow=False)
            y += 22

    @staticmethod
    def _stat(screen, x, y, w, name, ratio, color):
        draw_label(screen, name, (x, y), 16, SUBTLE, shadow=False)
        bx, bw = x + 54, w - 54
        pygame.draw.rect(screen, BLACK, (bx, y, bw, 14))
        pygame.draw.rect(screen, color, (bx + 2, y + 2, int((bw - 4) * min(1, ratio)), 10))
        pygame.draw.rect(screen, BORDER, (bx, y, bw, 14), 1)