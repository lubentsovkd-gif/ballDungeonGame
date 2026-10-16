# Снаряд-меч. Два состояния: FLYING (отскоки) и RETURNING (летит
# к герою сквозь блоки). on_hit — колбэк, который физика дёргает
# при каждом реальном попадании; через него StyleTracker узнаёт
# об уроне и убийствах. Константы — в settings.

from enum import Enum, auto
import math
import pygame

from settings import (
    BALL_COLOR,
    BALL_RADIUS, RETURN_SPEED, RETURN_HIT_DIST,
    BALL_IMG_SIZE, BALL_DAMAGE,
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
        """Принудительный возврат. НЕ триггерит переезд героя:
        recall — это команда на срочный возврат, а не приземление."""
        if self.state is ProjState.FLYING:
            self.state = ProjState.RETURNING

    def update(self, dt, room):
        if self.state is ProjState.FLYING:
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