# Герой. Владеет StyleTracker'ом. Возвращает из update() bool —
# завершился ли бросок (все мечи вернулись). Game использует этот
# флаг для enemy_turn(). Константы героя — здесь.

import pygame

from entities.projectile import Projectile, BALL_RADIUS
from settings import HERO_COLOR
from systems import assets
from systems.renderers import StyleRankRenderer
from systems.styles import StyleDisplay, StyleTracker
from systems.aiming import AimDots


MAX_BALLS          = 3
BALL_SPEED         = 520
SHOT_SPAWN_DELAY   = 0.2
HERO_RADIUS        = 14
HERO_IMG_SIZE      = (64 * 2, 58 * 2)
STYLE_ANCHOR_OFF_Y = 90   # смещение якоря ранга вверх от центра героя


class Hero:
    def __init__(self, pos, floor_y, max_balls=MAX_BALLS):
        self.pos = pygame.Vector2(pos)
        self.floor_y = floor_y
        self.max_balls = max_balls
        self.balls_in_hero = max_balls
        self.projectiles = []
        self.spawn_queue = []

        self._was_all_home = True
        self.style = StyleTracker(
            display=StyleDisplay(renderer=StyleRankRenderer())
        )

        self.aim = AimDots(bounces=2, radius=BALL_RADIUS)

    def all_balls_home(self):
        return (self.balls_in_hero == self.max_balls
                and not self.projectiles
                and not self.spawn_queue)

    def draw_aim(self, surface, target, room):
        if not self.can_shoot():
            return
        self.aim.draw(surface, origin=self.pos, target=target, room=room)

    def can_shoot(self):
        return self.all_balls_home()

    def shoot(self, direction):
        if not self.can_shoot():
            return
        d = pygame.Vector2(direction)
        if d.length_squared() == 0:
            return
        d = d.normalize()

        self.style.begin_throw()

        n = self.balls_in_hero
        self.balls_in_hero = 0

        origin = self.pos.copy()
        for i in range(n):
            delay = i * SHOT_SPAWN_DELAY
            self.spawn_queue.append((delay, origin, d * BALL_SPEED))

    def receive_ball(self):
        self.balls_in_hero = min(self.balls_in_hero + 1, self.max_balls)

    def recall_all(self):
        """Принудительный возврат всех снарядов. Полезно, если мечи
        застряли, бесконечно отскакивая между стенами."""
        for p in self.projectiles:
            p.recall()

        pending = len(self.spawn_queue)
        if pending:
            self.balls_in_hero = min(self.balls_in_hero + pending, self.max_balls)
            self.spawn_queue.clear()

    def update(self, dt, room):
        # Спавн из очереди.
        still_waiting = []
        for remaining, pos, vel in self.spawn_queue:
            remaining -= dt
            if remaining <= 0:
                self.projectiles.append(Projectile(pos, vel, self))
            else:
                still_waiting.append((remaining, pos, vel))
        self.spawn_queue = still_waiting

        for p in self.projectiles:
            p.update(dt, room)
        self.projectiles = [p for p in self.projectiles if p.alive]

        self.style.update(dt)

        # Детект перехода «только что вернулся последний меч».
        now_home = self.all_balls_home()
        throw_ended = now_home and not self._was_all_home
        if throw_ended:
            self.style.end_throw()
        self._was_all_home = now_home

        return throw_ended

    def draw(self, surface):
        for p in self.projectiles:
            p.draw(surface)

        img = assets.image("swordsman.png", HERO_IMG_SIZE)
        if img is None:
            pygame.draw.circle(surface, HERO_COLOR, self.pos, HERO_RADIUS)
        else:
            rect = img.get_rect(center=self.pos)
            surface.blit(img, rect)

        # Ранг стиля рисуется поверх всего, что есть у героя.
        self.style.draw(
            surface,
            anchor=(self.pos.x, self.pos.y - STYLE_ANCHOR_OFF_Y),
        )