from dataclasses import dataclass, field
from settings import GRAVITY, PLATFORM_HEIGHT, SCREEN_HEIGHT
from typing import Literal
import pygame


@dataclass(frozen=True)
class Skill:
    name: str
    kind: Literal['melee', 'projectile']
    cooldown_ms: int = 1000
    damage: int = 20
    duration_ms: int = 300               # how long a melee hitbox stays active (unused by projectiles)
    hitbox: tuple[int, int] = (60, 40)   # melee size (w, h)
    projectile_speed: float = 10         # horizontal speed, only for projectiles
    projectile_vy: float = -6            # initial vertical speed (negative = thrown upward)
    projectile_gravity: float = 0.25     # downward pull per frame (0 = straight line)
    projectile_size: tuple[int, int] | None = None  # scale the image to this; None = image's own size
    image: pygame.Surface | None = None  # projectile image (static)


@dataclass(frozen=True)
class Character:
    name: str
    width: int
    height: int
    speed: float = 5
    jump_strength: float = 15
    max_health: int = 100
    icon: pygame.Surface = None
    image: pygame.Surface = None         # static in-battle image
    skills: tuple[Skill, ...] = ()


@dataclass(frozen=True)
class Controls:
    right: int
    left: int
    jump: int
    skills: tuple[int, ...] = ()


@dataclass
class PreparationState:
    p1_pick: None | Character = None
    p2_pick: None | Character = None
    picker: Literal["p1", "p2"] = 'p1'

    def pick(self, character: Character):
        if self.picker == 'p1':
            self.p1_pick = character
            self.picker = 'p2'
        else:
            self.p2_pick = character
            self.picker = 'p1'


@dataclass
class Projectile:
    rect: pygame.Rect
    vx: float
    damage: int
    image: pygame.Surface | None = None
    vy: float = 0
    gravity: float = 0
    x: float = field(init=False)   # float position; Rect would truncate small velocities
    y: float = field(init=False)

    def __post_init__(self):
        self.x = self.rect.x
        self.y = self.rect.y

    def update(self):
        self.x += self.vx
        self.vy += self.gravity
        self.y += self.vy
        self.rect.topleft = (round(self.x), round(self.y))

    def draw(self, screen: pygame.Surface):
        if self.image is None:  # no image given: fall back to a plain rect
            pygame.draw.rect(screen, (255, 200, 0), self.rect)
        else:
            screen.blit(self.image, self.rect)


@dataclass
class PlayerState:
    character: Character
    controls: Controls
    x: float = 0
    y: float = 0
    vy: float = 0
    health: int = 0
    is_grounded: bool = True
    color: tuple[int, int, int] = (255, 255, 255)   # marker colour: tells the players apart
    rect: pygame.Rect = field(init=False)

    # skill state
    last_used: dict[int, int] = field(init=False, default_factory=dict)
    active_skill: Skill | None = field(init=False, default=None)
    skill_started: int = field(init=False, default=0)
    hit_landed: bool = field(init=False, default=False)
    projectiles: list[Projectile] = field(init=False, default_factory=list)
    last_cast_name: str = field(init=False, default='')
    last_cast_time: int = field(init=False, default=0)

    def __post_init__(self):
        self.health = self.character.max_health
        self.rect = pygame.Rect(self.x, self.y, self.character.width, self.character.height)

    # ---------- helpers ----------

    def facing(self, opponent) -> int:
        """1 = facing right, -1 = facing left."""
        return -1 if self.rect.left > opponent.rect.right else 1

    # ---------- skills ----------

    def can_use_skill(self, index: int) -> bool:
        """Each skill slot only waits on its own cooldown."""
        skill = self.character.skills[index]
        last = self.last_used.get(index)
        if last is None:
            return True
        return pygame.time.get_ticks() - last >= skill.cooldown_ms

    def use_skill(self, index: int, opponent):
        if index >= len(self.character.skills):
            return
        skill = self.character.skills[index]
        if not self.can_use_skill(index):
            return

        now = pygame.time.get_ticks()
        self.last_used[index] = now
        self.last_cast_name = skill.name
        self.last_cast_time = now
        self.active_skill = skill
        self.skill_started = now
        self.hit_landed = False

        if skill.kind == 'projectile':
            d = self.facing(opponent)
            image = skill.image
            if image is not None:
                if skill.projectile_size:
                    image = pygame.transform.scale(image, skill.projectile_size)
                if d == -1:
                    image = pygame.transform.flip(image, True, False)

            # size the hitbox from the image so what you see is what collides
            w, h = image.get_size() if image else (skill.projectile_size or (20, 10))
            x = self.rect.right if d == 1 else self.rect.left - w
            self.projectiles.append(Projectile(
                pygame.Rect(x, self.rect.centery - h // 2, w, h),
                skill.projectile_speed * d,
                skill.damage,
                image,
                skill.projectile_vy,
                skill.projectile_gravity,
            ))

    def handle_event(self, event: pygame.event.Event, opponent):
        """Call from the event loop. KEYDOWN so holding a key doesn't spam skills."""
        if event.type == pygame.KEYDOWN and event.key in self.controls.skills:
            self.use_skill(self.controls.skills.index(event.key), opponent)

    def update_skills(self, opponent, screen: pygame.Surface):
        now = pygame.time.get_ticks()

        # end the active skill
        skill = self.active_skill
        if skill and now - self.skill_started >= skill.duration_ms:
            self.active_skill = None
            skill = None

        # melee: damage once per use
        if skill and skill.kind == 'melee' and not self.hit_landed:
            w, h = skill.hitbox
            d = self.facing(opponent)
            x = self.rect.right if d == 1 else self.rect.left - w
            hitbox = pygame.Rect(x, self.rect.centery - h // 2, w, h)
            if hitbox.colliderect(opponent.rect):
                opponent.health -= skill.damage
                self.hit_landed = True

        # projectiles
        screen_rect = screen.get_rect()
        ground = SCREEN_HEIGHT - PLATFORM_HEIGHT
        for p in self.projectiles[:]:
            p.update()
            if p.rect.colliderect(opponent.rect):
                opponent.health -= p.damage
                self.projectiles.remove(p)
            elif (p.rect.bottom >= ground
                  or p.rect.right < 0 or p.rect.left > screen_rect.right):
                self.projectiles.remove(p)

    def cooldown_ratio(self, index: int) -> float:
        """0.0 = ready, 1.0 = just used."""
        last = self.last_used.get(index)
        if last is None:
            return 0.0
        skill = self.character.skills[index]
        return max(0.0, 1 - (pygame.time.get_ticks() - last) / skill.cooldown_ms)

    # ---------- movement ----------

    def move_left(self):
        self.rect.x -= self.character.speed

    def move_right(self):
        self.rect.x += self.character.speed

    def jump(self):
        if not self.is_grounded:
            return
        self.vy = self.character.jump_strength  # negative = up (y grows downward)
        self.is_grounded = False

    def listen(self, keys):
        if keys[self.controls.left]:
            self.move_left()
        if keys[self.controls.right]:
            self.move_right()
        if keys[self.controls.jump]:
            self.jump()


    def draw(self, screen: pygame.Surface, opponent):
        image = self.character.image
        if self.facing(opponent) == -1:
            image = pygame.transform.flip(image, True, False)

        screen.blit(image, self.rect.topleft)

        # colour marker  (P1 = blue, P2 = red)
        bar = pygame.Rect(self.rect.x, self.rect.bottom + 4, self.rect.width, 5)
        pygame.draw.rect(screen, (12, 12, 18), bar.inflate(4, 4))
        pygame.draw.rect(screen, self.color, bar)

        for p in self.projectiles:
            p.draw(screen)

    # ---------- update ----------

    def update(self, screen: pygame.Surface, opponent):
        self.rect.clamp_ip(screen.get_rect())

        self.rect.y += self.vy
        self.vy += GRAVITY

        ground = SCREEN_HEIGHT - PLATFORM_HEIGHT
        if self.vy >= 0 and self.rect.bottom >= ground:
            self.rect.bottom = ground
            self.is_grounded = True
            self.vy = 0

        self.update_skills(opponent, screen)