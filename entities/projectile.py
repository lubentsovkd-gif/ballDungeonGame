# Снаряд-меч. Два состояния: FLYING (отскоки + ускорение) и
# RETURNING (летит к герою с фиксированной скоростью).

from enum import Enum, auto
import math
import pygame

from settings import (
    BALL_COLOR,
    BALL_RADIUS, RETURN_SPEED, RETURN_HIT_DIST,
    BALL_IMG_SIZE, BALL_DAMAGE,
    BALL_ACCEL, BALL_MAX_SPEED,
)
from systems import assets
from systems.physics import move_and_bounce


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
            self._accelerate(dt)
            reached_floor = move_and_bounce(
                self, dt, room,
                on_hit=self._on_hit,
                stop_at_y=self.hero.floor_y,
            )
            if reached_floor:
                self.state = ProjState.RETURNING
                self.hero.on_projectile_return_start(self)
        else:
            to_hero = self.hero.pos - self.pos
            d = to_hero.length()
            step = RETURN_SPEED * dt

            if d < RETURN_HIT_DIST or d <= step:
                self.alive = False
                self.hero.receive_ball()
            else:
                self.vel = to_hero / d * RETURN_SPEED
                self.pos += self.vel * dt

    def _accelerate(self, dt):
        # Сохраняем направление, но увеличиваем модуль. Отскоки в
        # физике отражением модуль не меняют, поэтому прирост,
        # накопленный до удара, сохраняется и после.
        speed = self.vel.length()
        if speed < 1e-3:
            return
        new_speed = min(speed + BALL_ACCEL * dt, BALL_MAX_SPEED)
        self.vel *= new_speed / speed

    def _on_hit(self, block, damage_applied, killed):
        self.hero.style.add_damage(damage_applied)
        if killed:
            self.hero.style.add_kill()
        self.hero.register_hit(block)

    def draw(self, surface):
        img = assets.image("balls/sword.png", BALL_IMG_SIZE)
        if img is None:
            pygame.draw.circle(surface, BALL_COLOR, self.pos, self.radius)
            return
        angle = -math.degrees(math.atan2(self.vel.y, self.vel.x)) - 90
        rot = pygame.transform.rotate(img, angle)
        rect = rot.get_rect(center=self.pos)
        surface.blit(rot, rect)