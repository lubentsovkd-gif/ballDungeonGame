# Снаряд-меч. Добавлен _on_hit — callback, который физика дёргает
# при каждом реальном попадании. Все константы снаряда — здесь.

from enum import Enum, auto
import math
import pygame

from systems import assets
from systems.physics import move_and_bounce
from settings import BALL_COLOR


BALL_RADIUS      = 8
RETURN_SPEED     = 900
RETURN_HIT_DIST  = 16
BALL_IMG_SIZE    = (32, 32)
BALL_DAMAGE      = 1


class ProjState(Enum):
    FLYING = auto()
    RETURNING = auto()


class Projectile:
    def __init__(self, pos, velocity, hero,
                 radius=BALL_RADIUS, damage=BALL_DAMAGE):
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(velocity)
        self.radius = radius
        self.hero = hero
        self.state = ProjState.FLYING
        self.alive = True
        self.damage = damage

    def recall(self):
        if self.state is ProjState.FLYING:
            self.state = ProjState.RETURNING

    def update(self, dt, room):
        if self.state is ProjState.FLYING:
            move_and_bounce(self, dt, room, on_hit=self._on_hit)
            if self.pos.y + self.radius >= self.hero.floor_y:
                self.state = ProjState.RETURNING
        else:
            to_hero = self.hero.pos - self.pos
            d = to_hero.length()
            if d < RETURN_HIT_DIST:
                self.alive = False
                self.hero.receive_ball()
            else:
                self.vel = to_hero / d * RETURN_SPEED
                self.pos += self.vel * dt

    def _on_hit(self, damage_applied, killed):
        self.hero.style.add_damage(damage_applied)
        if killed:
            self.hero.style.add_kill()

    def draw(self, surface):
        img = assets.image("sword.png", BALL_IMG_SIZE)
        if img is None:
            pygame.draw.circle(surface, BALL_COLOR, self.pos, self.radius)
            return
        angle = -math.degrees(math.atan2(self.vel.y, self.vel.x)) - 90
        rot = pygame.transform.rotate(img, angle)
        rect = rot.get_rect(center=self.pos)
        surface.blit(rot, rect)