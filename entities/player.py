import pygame
from common import load_sprite
from settings import SCREEN_HEIGHT, SCREEN_WIDTH


class Player:
    def __init__(self, player_slot, name, width, height, step_distance, jump_power, design_filename):
        self.player_slot = player_slot
        self.name = name

        self.y = SCREEN_HEIGHT - height - 10 #10 = PLATFORM HEIGHT
        self.x = 5 if player_slot == 'p1' else SCREEN_WIDTH - width - 5

        self.velocity_y = 0
        self.gravity = 0.8
        self.jump_power = jump_power
        self.is_grounded = True

        self.keys = {
            "jump": pygame.K_w if player_slot == 'p1' else pygame.K_UP,
            "right": pygame.K_d if player_slot == 'p1' else pygame.K_RIGHT,
            "left": pygame.K_a if player_slot == 'p1' else pygame.K_LEFT,
        }
        
        self.width = width
        self.height = height

        self.step_distance = step_distance
        self.sprite = load_sprite(design_filename, width, height)

        self.rect = pygame.Rect(self.x, self.y, width, height)

    def draw(self, screen):
        screen.blit(self.sprite, self.rect)

    def set_opponent(self, player):
        self.opponent = player

    def move_left(self):
        self.rect.x -= self.step_distance

    def move_right(self):
        self.rect.x += self.step_distance 

    def jump(self):
        if self.is_grounded:
            self.velocity_y = self.jump_power
            self.is_grounded = False

    def resolve_player_collision(self):
        if not self.rect.colliderect(self.opponent.rect):
            return
        
        if self.rect.bottom <= self.opponent.rect.top:
            self.rect.bottom = self.opponent.rect.top
            return

        if self.rect.top >= self.opponent.rect.bottom:
            self.rect.top = self.opponent.rect.bottom
            return


        if self.rect.centerx < self.opponent.rect.centerx:
            self.rect.right = self.opponent.rect.left
        else:
            self.rect.left = self.opponent.rect.right


    

    def listen(self, screen_bounds, keys):
        if keys[self.keys['left']]:
            self.move_left()
        if keys[self.keys['right']]:
            self.move_right()
        if keys[self.keys['jump']]:
            self.jump()

        self.velocity_y += self.gravity
        self.rect.y += self.velocity_y
        
        
        if self.rect.bottom >= SCREEN_HEIGHT - 10:
            self.is_grounded = True
            self.rect.bottom = SCREEN_HEIGHT - 10
            self.velocity_y = 0

        self.rect.clamp_ip(screen_bounds)
        self.resolve_player_collision()

        


    